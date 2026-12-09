
import axios, { type InternalAxiosRequestConfig } from "axios";
import { tokenStore } from "./tokenStore";
// Cookies are scoped to a host, not a port. Keep the API hostname aligned
// with the browser's hostname so localhost/127.0.0.1 mismatches are visible.

export const BASE_URL =
  window.RUNTIME_CONFIG?.API_URL ||
  import.meta.env.VITE_API_URL ||
  `${window.location.protocol}//${window.location.hostname}:8000/api/v1`;

const API_ORIGIN = new URL(BASE_URL, window.location.href).origin;

export function resolveUploadUrl(path: string): string {
  return new URL(path, `${API_ORIGIN}/`).toString();
}

const apiOrigin = new URL(BASE_URL, window.location.href).hostname;
if (apiOrigin !== window.location.hostname) {
  console.error(
    `API hostname (${apiOrigin}) differs from frontend hostname ` +
      `(${window.location.hostname}); browser refresh cookies will not be shared.`,
  );
}

const api = axios.create({
  baseURL: BASE_URL,
  withCredentials: true,
  headers: {
    "Content-Type": "application/json",
  },
});
// username/image:version 
// Separate instance: refresh requests must not recursively
// trigger the same response interceptor.
const refreshClient = axios.create({
  baseURL: BASE_URL,
  withCredentials: true,
  headers: {
    "Content-Type": "application/json",
  },
});

interface RetryableRequest extends InternalAxiosRequestConfig {
  _retry?: boolean;
}

interface TokenResponse { access_token: string }

let refreshPromise: Promise<string> | null = null; 

function hasStoredSession(): boolean {
  return localStorage.getItem("hasSession") === "true";
}

// Attach access token to every outgoing request.
api.interceptors.request.use((config) => {
  // Let the browser add the multipart boundary for FormData requests.
  if (typeof FormData !== "undefined" && config.data instanceof FormData) {
    config.headers.delete("Content-Type");
  }

  const accessToken = tokenStore.get() 

  if (accessToken) {
    config.headers.Authorization = `Bearer ${accessToken}`;
  }

  return config;
});

// Catch expired access tokens.
api.interceptors.response.use(
  (response) => response,

  async (error) => {
    const originalRequest = error.config as RetryableRequest | undefined;

    if (
      error.response?.status !== 401 ||
      !originalRequest ||
      originalRequest._retry
    ) {
      return Promise.reject(error);
    }

    const url = originalRequest.url ?? "";

    const excludedEndpoints = [
      "/auth/login",
      "/auth/signup",
      "/auth/refresh",
      "/auth/logout",
    ];

    if (excludedEndpoints.some((endpoint) => url.includes(endpoint))) {
      return Promise.reject(error) 
    }

    // Public pages can make API calls too. Only attempt cookie refresh when
    // the user has previously established an authenticated session.
    if (!hasStoredSession()) {
      return Promise.reject(error);
    }

    originalRequest._retry = true;

    try {
      // If another request is already refreshing,
      // wait for that same refresh operation.
      if (!refreshPromise) {
        refreshPromise = refreshClient.post<TokenResponse>("/auth/refresh").then(
          (response) => {
            const newAccessToken = response.data.access_token ; 
            tokenStore.set(newAccessToken ) 
            return newAccessToken
          }
        ).finally(()=>{
          refreshPromise = null 
        })
      }

      const newAccessToken = await refreshPromise;

      originalRequest.headers.Authorization =
        `Bearer ${newAccessToken}`;

      // Retry the original failed request.
      return api(originalRequest);
    } catch (refreshError) {
      // A rejected refresh cookie means the session is gone. Network and 5xx
      // errors are temporary and must not log the user out.
      if (axios.isAxiosError(refreshError) && refreshError.response?.status === 401) {
        tokenStore.clear();
        localStorage.removeItem("hasSession");
        window.dispatchEvent(new Event("auth:session-expired"));
      }

      return Promise.reject(refreshError);
    }
  }
);

export default api;
