import { useCallback, useEffect, useRef, useState } from "react";
import axios from "axios";
import {
  Search,
  MapPin,
  ClipboardList,
  Filter,
  RefreshCw,
  ChevronLeft,
  ChevronRight,
  AlertCircle,
  ArrowRight,
} from "lucide-react";
import { Link } from "react-router-dom";
import api from "../../lib/api";

type AssignmentType =
  | "rescue"
  | "transport"
  | "vaccination"
  | "sterilization"
  | "medical_care"
  | "feeding"
  | "other";

type AssignmentPriority = "low" | "normal" | "high" | "urgent";

interface WorkAssignment {
  id: number;
  report_id: number;
  title: string;
  task_type: AssignmentType;
  priority: AssignmentPriority;
  status: string;
  assigned_to: number | null;
  created_at: string;
}

interface AvailableFilters {
  search: string;
  task_type: string;
  priority: string;
}

const PAGE_SIZE = 12;

const TASK_TYPES: AssignmentType[] = [
  "rescue",
  "transport",
  "vaccination",
  "sterilization",
  "medical_care",
  "feeding",
  "other",
];

const PRIORITIES: AssignmentPriority[] = ["low", "normal", "high", "urgent"];

const priorityStyles: Record<string, string> = {
  LOW: "bg-slate-100 text-slate-600",
  NORMAL: "bg-blue-50 text-blue-700",
  HIGH: "bg-orange-50 text-orange-700",
  URGENT: "bg-red-50 text-red-700",
};

const inputStyle =
  "w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm text-[#101d43] outline-none transition focus:border-indigo-400 focus:ring-2 focus:ring-indigo-100";

function formatLabel(value: string) {
  return value
    .replaceAll("_", " ")
    .toLowerCase()
    .replace(/\b\w/g, (c) => c.toUpperCase());
}

function formatDate(value: string) {
  return new Date(value).toLocaleDateString("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

export default function AvailableTasksPage() {
  const [tasks, setTasks] = useState<WorkAssignment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [totalLoaded, setTotalLoaded] = useState(0);
  const [retryKey, setRetryKey] = useState(0);
  const [failedStatus, setFailedStatus] = useState<number | null>(null);
  const requestId = useRef(0);

  const [page, setPage] = useState(0);

  const [filters, setFilters] = useState<AvailableFilters>({
    search: "",
    task_type: "",
    priority: "",
  });

  const [searchInput, setSearchInput] = useState("");

  // Debounced search
  useEffect(() => {
    const timer = window.setTimeout(() => {
      const search = searchInput.trim();
      setFilters((prev) =>
        prev.search === search ? prev : { ...prev, search },
      );
      setPage(0);
    }, 400);

    return () => window.clearTimeout(timer);
  }, [searchInput]);

  const fetchTasks = useCallback(
    async (signal: AbortSignal) => {
      const currentRequest = ++requestId.current;
      setLoading(true);
      setError("");
      setFailedStatus(null);
      try {
        const params: Record<string, string | number> = {
          limit: PAGE_SIZE,
          offset: page * PAGE_SIZE,
        };
        Object.entries(filters).forEach(([key, value]) => {
          const normalized = value.trim();
          if (normalized) params[key] = normalized;
        });

        const response = await api.get<WorkAssignment[]>(
          "/assignments/available",
          {
            params,
            signal,
          },
        );
        if (currentRequest === requestId.current) {
          setTasks(response.data);
          setTotalLoaded(response.data.length);
        }
      } catch (err: unknown) {
        if (signal.aborted) return;
        console.error("Failed to fetch available tasks:", err);
        if (axios.isAxiosError(err)) {
          const status = err.response?.status;
          setFailedStatus(status ?? null);
          if (!err.response) {
            setError(
              "We couldn’t reach the server. Check your connection, then retry.",
            );
          } else if (status === 401) {
            setError(
              "Your session expired. Sign in again, then reload available tasks.",
            );
          } else if (status === 403) {
            setError(
              "Your account doesn’t have permission to view available tasks. Make sure you’re signed in as an approved volunteer.",
            );
          } else if (status === 422) {
            const detail = err.response.data?.detail;
            const message = Array.isArray(detail)
              ? detail
                  .map((issue: { loc?: (string | number)[]; msg?: string }) => {
                    const field = issue.loc?.at(-1);
                    const label =
                      field === "pincode"
                        ? "Pincode"
                        : field === "district"
                          ? "District"
                          : field === "task_type"
                            ? "Task type"
                            : field === "priority"
                              ? "Priority"
                              : String(field ?? "Filter");
                    return `${label}: ${issue.msg ?? "is invalid"}`;
                  })
                  .join(" ")
              : typeof detail === "string"
                ? detail
                : "The server rejected the filter values.";
            setError(`The server rejected these filters. ${message}`);
          } else if (status && status >= 500) {
            setError(
              "The server had a problem loading tasks. Try again in a moment.",
            );
          } else {
            setError(
              `Tasks couldn’t be loaded (HTTP ${status ?? "error"}). Try again.`,
            );
          }
        } else {
          setError(
            "Something unexpected happened while loading tasks. Try again.",
          );
        }
        if (currentRequest !== requestId.current) return;
      } finally {
        if (!signal.aborted) setLoading(false);
      }
    },
    [filters, page],
  );

  useEffect(() => {
    const controller = new AbortController();
    void fetchTasks(controller.signal);
    return () => controller.abort();
  }, [fetchTasks, retryKey]);

  function updateFilter(key: keyof AvailableFilters, value: string) {
    setFilters((prev) => ({ ...prev, [key]: value }));
    setPage(0);
  }

  function clearFilters() {
    setSearchInput("");
    setFilters({
      search: "",
      task_type: "",
      priority: "",
    });
    setPage(0);
  }

  const hasFilters = Object.values(filters).some(Boolean);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#101d43]">
            Available Tasks
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Find opportunities to make a difference in your community.
          </p>
        </div>

        <button
          onClick={() => {
            setPage(0);
            setRetryKey((key) => key + 1);
          }}
          className="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 transition hover:bg-slate-50"
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {/* Information card */}
      <div className="rounded-2xl border border-indigo-100 bg-indigo-50/70 p-4">
        <div className="flex items-start gap-3">
          <div className="rounded-xl bg-white p-2 text-indigo-600">
            <ClipboardList size={21} />
          </div>
          <div>
            <h3 className="font-semibold text-[#101d43]">
              Your next opportunity to help
            </h3>
            <p className="mt-1 text-sm text-slate-600">
              Browse available rescue, vaccination, medical care and other
              community assignments.
            </p>
          </div>
        </div>
      </div>

      {/* Search and filters */}
      <div className="space-y-4 rounded-2xl border border-slate-200 bg-white p-4 sm:p-5">
        <div className="relative">
          <Search
            size={18}
            className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400"
          />
          <input
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
            placeholder="Search tasks..."
            className={`${inputStyle} pl-10`}
          />
        </div>

        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 text-sm font-semibold text-[#101d43]">
            <Filter size={16} />
            Filters
          </div>

          {hasFilters && (
            <button
              onClick={clearFilters}
              className="text-xs font-semibold text-indigo-600 hover:text-indigo-700"
            >
              Clear all
            </button>
          )}
        </div>

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <select
            value={filters.task_type}
            onChange={(e) => updateFilter("task_type", e.target.value)}
            className={inputStyle}
          >
            <option value="">All task types</option>
            {TASK_TYPES.map((type) => (
              <option key={type} value={type}>
                {formatLabel(type)}
              </option>
            ))}
          </select>

          <select
            value={filters.priority}
            onChange={(e) => updateFilter("priority", e.target.value)}
            className={inputStyle}
          >
            <option value="">All priorities</option>
            {PRIORITIES.map((priority) => (
              <option key={priority} value={priority}>
                {formatLabel(priority)}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Results heading */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="font-semibold text-[#101d43]">Opportunities</h2>
          <p className="text-xs text-slate-500">
            {loading
              ? "Loading tasks..."
              : `${tasks.length} tasks on this page`}
          </p>
        </div>
      </div>

      {/* Loading */}
      {loading && (
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <div
              key={i}
              className="h-52 animate-pulse rounded-2xl border border-slate-200 bg-white"
            />
          ))}
        </div>
      )}

      {/* Error */}
      {!loading && error && (
        <div className="rounded-2xl border border-red-100 bg-red-50 p-5 text-center">
          <AlertCircle className="mx-auto text-red-500" size={25} />
          <h3 className="mt-2 font-semibold text-red-900">
            Couldn’t load tasks
          </h3>
          <p className="mx-auto mt-1 max-w-xl text-sm text-red-800">{error}</p>
          {failedStatus === 422 && (
            <p className="mt-2 text-xs text-red-700">
              Review the filter values and try again.
            </p>
          )}
          <div className="mt-4 flex flex-wrap justify-center gap-3">
            <button
              onClick={() => setRetryKey((key) => key + 1)}
              className="inline-flex items-center gap-2 rounded-lg bg-red-700 px-4 py-2 text-sm font-semibold text-white hover:bg-red-800"
            >
              <RefreshCw size={15} /> Retry
            </button>
            {hasFilters && (
              <button
                onClick={clearFilters}
                className="rounded-lg border border-red-200 bg-white px-4 py-2 text-sm font-semibold text-red-800 hover:bg-red-100"
              >
                Clear filters
              </button>
            )}
          </div>
        </div>
      )}

      {/* Empty state */}
      {!loading && !error && tasks.length === 0 && (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white px-5 py-14 text-center">
          <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-600">
            <ClipboardList size={27} />
          </div>
          <h3 className="mt-4 font-semibold text-[#101d43]">No tasks found</h3>
          <p className="mx-auto mt-1 max-w-sm text-sm text-slate-500">
            There are no available assignments matching your filters. Try
            changing your search criteria.
          </p>
          {hasFilters && (
            <button
              onClick={clearFilters}
              className="mt-4 text-sm font-semibold text-indigo-600"
            >
              Clear filters
            </button>
          )}
        </div>
      )}

      {/* Assignment cards */}
      {!loading && !error && tasks.length > 0 && (
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {tasks.map((task) => (
            <Link
              key={task.id}
              to={`/volunteer/assignments/${task.id}?from=available`}
              className="group flex flex-col rounded-2xl border border-slate-200 bg-white p-5 transition hover:-translate-y-0.5 hover:border-indigo-200 hover:shadow-lg hover:shadow-indigo-900/5"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="rounded-lg bg-slate-100 px-2.5 py-1 text-[11px] font-semibold tracking-wide text-slate-600">
                  {formatLabel(task.task_type)}
                </span>

                <span
                  className={`rounded-lg px-2.5 py-1 text-[11px] font-bold ${priorityStyles[task.priority] ?? priorityStyles.NORMAL}`}
                >
                  {formatLabel(task.priority)}
                </span>
              </div>

              <h3 className="mt-4 line-clamp-2 font-semibold leading-6 text-[#101d43]">
                {task.title}
              </h3>

              <div className="mt-4 space-y-2 text-xs text-slate-500">
                <div className="flex items-center gap-2">
                  <ClipboardList size={15} />
                  Assignment #{task.id}
                </div>

                <div className="flex items-center gap-2">
                  <MapPin size={15} />
                  Report #{task.report_id}
                </div>

                <div className="flex items-center gap-2">
                  <span className="h-2 w-2 rounded-full bg-emerald-500" />
                  Created {formatDate(task.created_at)}
                </div>
              </div>

              <div className="mt-auto pt-5">
                <div className="mb-3 flex items-center justify-between border-t border-slate-100 pt-3">
                  <span className="text-xs text-slate-500">
                    Assignment status
                  </span>
                  <span className="text-xs font-semibold text-emerald-600">
                    {formatLabel(task.status)}
                  </span>
                </div>

                <div className="flex items-center justify-between">
                  <span className="text-xs font-medium text-slate-400">
                    #{task.id}
                  </span>
                  <span className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600">
                    View details <ArrowRight size={14} />
                  </span>
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}

      {/* Pagination */}
      {!loading && !error && (
        <div className="flex items-center justify-between border-t border-slate-200 pt-5">
          <p className="text-xs text-slate-500">
            Showing {tasks.length} results
          </p>

          <div className="flex items-center gap-2">
            <button
              disabled={page === 0}
              onClick={() => setPage((p) => p - 1)}
              className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-white disabled:cursor-not-allowed disabled:opacity-40"
              aria-label="Previous page"
            >
              <ChevronLeft size={18} />
            </button>

            <span className="px-2 text-sm font-medium text-[#101d43]">
              {page + 1}
            </span>

            <button
              disabled={totalLoaded < PAGE_SIZE}
              onClick={() => setPage((p) => p + 1)}
              className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-white disabled:cursor-not-allowed disabled:opacity-40"
              aria-label="Next page"
            >
              <ChevronRight size={18} />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
