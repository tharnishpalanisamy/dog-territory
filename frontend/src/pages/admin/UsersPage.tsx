import { useCallback, useEffect, useState } from "react";
import axios from "axios";
import { AlertCircle, ArrowLeft, ChevronLeft, ChevronRight, Loader2, RefreshCw, Search, ShieldCheck, UserRound, Users } from "lucide-react";
import { Link, useParams } from "react-router-dom";
import type { ReactNode } from "react";
import api from "../../lib/api";

type AdminUser = {
  id: number; username: string; email: string; phone_number: string | null; role: string;
  state: string | null; district: string | null; area_name: string | null; pincode: string | null;
  is_active: boolean; created_at: string;
};
type UserPage = { items: AdminUser[]; total: number; limit: number; offset: number };
const pageSize = 20;
const inputClass = "rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm text-slate-700 outline-none focus:border-indigo-400 focus:ring-2 focus:ring-indigo-100";

function describeRequestError(error: unknown, action: string) {
  if (!axios.isAxiosError(error)) return `Something unexpected happened while ${action}.`;
  if (!error.response) return `The API server could not be reached while ${action}. Check that the backend is running and try again.`;

  const status = error.response.status;
  const detail = error.response.data?.detail;
  const serverMessage = typeof detail === "string" ? detail : null;
  if (status === 401) return "Your admin session has expired. Sign in again, then retry.";
  if (status === 403) return serverMessage || "Your account does not have permission to manage users.";
  if (status >= 500) {
    const likelyMigrationError = typeof detail === "string" && /is_active|column .* does not exist/i.test(detail);
    return likelyMigrationError
      ? "The database is missing the user status update. Apply the latest backend migration, then retry."
      : `The server failed while ${action}. Check the backend logs for details, then retry.`;
  }
  if (serverMessage) return serverMessage;
  return `Could not complete this request (HTTP ${status}). Please retry.`;
}

function ErrorPanel({ message, onRetry, retrying }: { message: string; onRetry: () => void; retrying: boolean }) {
  return <div role="alert" className="flex flex-col gap-4 rounded-2xl border border-red-200 bg-red-50 p-5 sm:flex-row sm:items-center sm:justify-between">
    <div className="flex gap-3"><AlertCircle className="mt-0.5 shrink-0 text-red-600" size={20}/><div><p className="font-semibold text-red-900">Users could not be loaded</p><p className="mt-1 text-sm leading-6 text-red-800">{message}</p></div></div>
    <button type="button" onClick={onRetry} disabled={retrying} className="inline-flex shrink-0 items-center justify-center gap-2 self-start rounded-xl border border-red-200 bg-white px-4 py-2.5 text-sm font-semibold text-red-800 hover:bg-red-100 disabled:opacity-60 sm:self-auto"><RefreshCw size={15} className={retrying ? "animate-spin" : ""}/>{retrying ? "Retrying…" : "Try again"}</button>
  </div>;
}

function UserStatus({ active }: { active: boolean }) {
  return <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${active ? "bg-emerald-50 text-emerald-700" : "bg-slate-100 text-slate-600"}`}>{active ? "Active" : "Deactivated"}</span>;
}

export default function AdminUsersPage() {
  const [data, setData] = useState<UserPage>({ items: [], total: 0, limit: pageSize, offset: 0 });
  const [search, setSearch] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [role, setRole] = useState("");
  const [status, setStatus] = useState("");
  const [page, setPage] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [busyId, setBusyId] = useState<number | null>(null);

  useEffect(() => {
    const timeoutId = window.setTimeout(() => setDebouncedSearch(search.trim()), 350);
    return () => window.clearTimeout(timeoutId);
  }, [search]);

  const load = useCallback(async (controller = new AbortController()) => {
    setLoading(true); setError("");
    try {
      const response = await api.get<UserPage>("/admin/users", { params: {
        limit: pageSize, offset: page * pageSize, search: debouncedSearch || undefined,
        role: role || undefined, is_active: status === "active" ? true : status === "inactive" ? false : undefined,
      }, signal: controller.signal });
      setData(response.data);
    } catch (requestError) {
      if (!axios.isCancel(requestError)) setError(describeRequestError(requestError, "loading users"));
    } finally {
      if (!controller.signal.aborted) setLoading(false);
    }
  }, [debouncedSearch, page, role, status]);
  useEffect(() => {
    const controller = new AbortController();
    void load(controller);
    return () => controller.abort();
  }, [load]);

  async function setUserActive(user: AdminUser) {
    setBusyId(user.id); setError("");
    try { await api.patch(`/admin/users/${user.id}/status`, { is_active: !user.is_active }); await load(); }
    catch (requestError) { setError(describeRequestError(requestError, `updating ${user.username}'s access`)); }
    finally { setBusyId(null); }
  }

  const pages = Math.max(1, Math.ceil(data.total / pageSize));
  function resetPage(action: () => void) { action(); setPage(0); }
  return <section className="space-y-6">
    <header><p className="text-sm font-semibold uppercase tracking-wider text-indigo-600">Administration</p><h1 className="mt-1 text-3xl font-bold text-slate-900">Users</h1><p className="mt-2 text-sm text-slate-500">Browse accounts, inspect profiles, and manage access.</p></header>
    <div className="flex flex-wrap gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
      <label className="relative min-w-60 flex-1"><span className="sr-only">Search users</span><Search aria-hidden="true" size={16} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"/><input className={`${inputClass} w-full pl-11`} placeholder="Search name, email, or phone" value={search} onChange={(e) => resetPage(() => setSearch(e.target.value))}/></label>
      <label><span className="sr-only">Filter by role</span><select className={inputClass} value={role} onChange={(e) => resetPage(() => setRole(e.target.value))}><option value="">All roles</option><option value="user">User</option><option value="volunteer">Volunteer</option><option value="veterinarian">Veterinarian</option><option value="admin">Admin</option></select></label>
      <label><span className="sr-only">Filter by status</span><select className={inputClass} value={status} onChange={(e) => resetPage(() => setStatus(e.target.value))}><option value="">All statuses</option><option value="active">Active</option><option value="inactive">Deactivated</option></select></label>
    </div>
    {error && !loading && <ErrorPanel message={error} onRetry={() => void load()} retrying={loading}/>}
    <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
      {loading ? <div className="flex justify-center py-16"><Loader2 className="animate-spin text-indigo-600"/></div> : error ? <div className="py-10 text-center text-sm text-slate-500">User data is unavailable until the request succeeds.</div> : data.items.length === 0 ? <div className="py-16 text-center text-slate-500"><Users className="mx-auto mb-3 text-slate-300"/><p>No users match these filters.</p></div> : <>
        <div className="overflow-x-auto"><table className="w-full min-w-[760px] text-left"><thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500"><tr><th className="px-5 py-3">User</th><th className="px-5 py-3">Role</th><th className="px-5 py-3">Joined</th><th className="px-5 py-3">Status</th><th className="px-5 py-3 text-right">Actions</th></tr></thead><tbody className="divide-y divide-slate-100">{data.items.map((user) => <tr key={user.id} className="hover:bg-slate-50/70"><td className="px-5 py-4"><Link to={`/admin/users/${user.id}`} className="font-semibold text-slate-900 hover:text-indigo-700">{user.username}</Link><p className="mt-1 text-sm text-slate-500">{user.email}</p></td><td className="px-5 py-4"><span className="capitalize text-sm text-slate-700">{user.role}</span></td><td className="px-5 py-4 text-sm text-slate-500">{new Date(user.created_at).toLocaleDateString()}</td><td className="px-5 py-4"><UserStatus active={user.is_active}/></td><td className="px-5 py-4 text-right"><div className="inline-flex gap-2"><Link to={`/admin/users/${user.id}`} className="rounded-lg border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50">View</Link><button disabled={busyId === user.id} onClick={() => void setUserActive(user)} className={`rounded-lg px-3 py-2 text-xs font-semibold disabled:opacity-50 ${user.is_active ? "bg-red-50 text-red-700 hover:bg-red-100" : "bg-emerald-50 text-emerald-700 hover:bg-emerald-100"}`}>{busyId === user.id ? "Saving…" : user.is_active ? "Deactivate" : "Activate"}</button></div></td></tr>)}</tbody></table></div>
        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 px-5 py-4"><p className="text-sm text-slate-500">Showing {data.offset + 1}–{Math.min(data.offset + data.items.length, data.total)} of {data.total}</p><div className="flex items-center gap-3"><span className="text-sm text-slate-500">Page {page + 1} of {pages}</span><button aria-label="Previous page" disabled={page === 0} onClick={() => setPage((p) => p - 1)} className="rounded-lg border p-2 disabled:opacity-40"><ChevronLeft size={17}/></button><button aria-label="Next page" disabled={page + 1 >= pages} onClick={() => setPage((p) => p + 1)} className="rounded-lg border p-2 disabled:opacity-40"><ChevronRight size={17}/></button></div></div>
      </>}
    </div>
  </section>;
}

export function AdminUserDetailsPage() {
  const { id } = useParams();
  const [user, setUser] = useState<AdminUser | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const load = useCallback(async () => {
    setLoading(true); setError("");
    try { const response = await api.get<AdminUser>(`/admin/users/${id}`); setUser(response.data); }
    catch (requestError) { setError(describeRequestError(requestError, "loading this user")); }
    finally { setLoading(false); }
  }, [id]);
  useEffect(() => { void load(); }, [load]);
  async function toggleStatus() {
    if (!user) return;
    setBusy(true); setError("");
    try { const response = await api.patch<AdminUser>(`/admin/users/${user.id}/status`, { is_active: !user.is_active }); setUser(response.data); }
    catch (requestError) { setError(describeRequestError(requestError, "updating this user's access")); }
    finally { setBusy(false); }
  }
  return <section className="mx-auto max-w-3xl space-y-6"><Link to="/admin/users" className="inline-flex items-center gap-2 text-sm font-semibold text-slate-600 hover:text-indigo-700"><ArrowLeft size={17}/> Back to users</Link>
    {loading ? <div className="flex justify-center py-20"><Loader2 className="animate-spin text-indigo-600"/></div> : error && !user ? <ErrorPanel message={error} onRetry={() => void load()} retrying={loading}/> : user && <><header><p className="text-sm font-semibold uppercase tracking-wider text-indigo-600">User profile</p><h1 className="mt-1 text-3xl font-bold text-slate-900">{user.username}</h1><p className="mt-2 text-sm text-slate-500">Account #{user.id}</p></header>{error && <ErrorPanel message={error} onRetry={() => void load()} retrying={busy}/>}<article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"><div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-100 pb-5"><div className="flex items-center gap-3"><div className="rounded-xl bg-indigo-50 p-3 text-indigo-600"><UserRound/></div><div><h2 className="font-bold text-slate-900">Account details</h2><p className="text-sm text-slate-500">Registered {new Date(user.created_at).toLocaleDateString()}</p></div></div><div className="flex items-center gap-3"><UserStatus active={user.is_active}/><button disabled={busy} onClick={() => void toggleStatus()} className={`rounded-xl px-4 py-2.5 text-sm font-semibold text-white disabled:opacity-50 ${user.is_active ? "bg-red-600 hover:bg-red-700" : "bg-emerald-600 hover:bg-emerald-700"}`}>{busy ? "Saving…" : user.is_active ? "Deactivate account" : "Activate account"}</button></div></div><dl className="grid gap-5 pt-5 sm:grid-cols-2"><Detail label="Email" value={user.email}/><Detail label="Phone" value={user.phone_number}/><Detail label="Role" value={<span className="inline-flex items-center gap-1 capitalize"><ShieldCheck size={15}/>{user.role}</span>}/><Detail label="Location" value={[user.area_name, user.district, user.state, user.pincode].filter(Boolean).join(", ") || null}/></dl></article></>}
  </section>;
}

function Detail({ label, value }: { label: string; value: ReactNode }) { return <div><dt className="text-xs font-semibold uppercase tracking-wide text-slate-400">{label}</dt><dd className="mt-1 text-sm font-medium text-slate-800">{value || "Not provided"}</dd></div>; }
