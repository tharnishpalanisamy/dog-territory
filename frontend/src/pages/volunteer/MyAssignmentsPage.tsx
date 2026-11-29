
import { useCallback, useEffect, useState } from "react";
import axios from "axios";
import { Link } from "react-router-dom";
import {
  Search,
  ClipboardList,
  RefreshCw,
  ChevronLeft,
  ChevronRight,
  Clock3,
  CheckCircle2,
  CircleDot,
  AlertCircle,
  ArrowUpDown,
  Filter,
} from "lucide-react";

import api from "../../lib/api";

type AssignmentStatus =
  | "open"
  | "assigned"
  | "accepted"
  | "in_progress"
  | "completed"
  | "cancelled";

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
  status: AssignmentStatus;
  assigned_to: number | null;
  created_at: string;
}

type StatusFilter = "" | AssignmentStatus;

const PAGE_SIZE = 12;

const STATUS_OPTIONS: {
  value: StatusFilter;
  label: string;
}[] = [
  { value: "", label: "All" },
  { value: "assigned", label: "Assigned" },
  { value: "accepted", label: "Accepted" },
  { value: "in_progress", label: "In Progress" },
  { value: "completed", label: "Completed" },
  { value: "cancelled", label: "Cancelled" },
];

const TASK_TYPES: AssignmentType[] = [
  "rescue",
  "transport",
  "vaccination",
  "sterilization",
  "medical_care",
  "feeding",
  "other",
];

const PRIORITIES: AssignmentPriority[] = [
  "low",
  "normal",
  "high",
  "urgent",
];

const statusStyles: Record<AssignmentStatus, string> = {
  open: "bg-slate-100 text-slate-600",
  assigned: "bg-violet-50 text-violet-700",
  accepted: "bg-blue-50 text-blue-700",
  in_progress: "bg-amber-50 text-amber-700",
  completed: "bg-emerald-50 text-emerald-700",
  cancelled: "bg-red-50 text-red-700",
};

const priorityStyles: Record<AssignmentPriority, string> = {
  low: "bg-slate-100 text-slate-600",
  normal: "bg-blue-50 text-blue-700",
  high: "bg-orange-50 text-orange-700",
  urgent: "bg-red-50 text-red-700",
};

const inputStyle =
  "w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm text-[#101d43] outline-none transition focus:border-indigo-400 focus:ring-2 focus:ring-indigo-100";

function formatLabel(value: string) {
  return value
    .replaceAll("_", " ")
    .toLowerCase()
    .replace(/\b\w/g, char => char.toUpperCase());
}

function formatDate(value: string) {
  return new Date(value).toLocaleDateString("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

function getStatusIcon(status: AssignmentStatus) {
  switch (status) {
    case "completed":
      return CheckCircle2;
    case "in_progress":
      return Clock3;
    case "accepted":
      return CircleDot;
    default:
      return ClipboardList;
  }
}

export default function MyAssignmentsPage() {
  const [assignments, setAssignments] = useState<WorkAssignment[]>([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  const [page, setPage] = useState(1);
  const [pageSize] = useState(PAGE_SIZE);

  const [status, setStatus] = useState<StatusFilter>("");
  const [taskType, setTaskType] = useState("");
  const [priority, setPriority] = useState("");

  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");

  const [sortBy, setSortBy] = useState<
    "created_at" | "priority" | "accepted_at" | "completed_at"
  >("created_at");

  const [sortOrder, setSortOrder] = useState<"asc" | "desc">("desc");

  // Debounced search
  useEffect(() => {
    const timer = window.setTimeout(() => {
      setSearch(searchInput.trim());
      setPage(1);
    }, 400);

    return () => window.clearTimeout(timer);
  }, [searchInput]);

  const fetchAssignments = useCallback(
    async (signal: AbortSignal) => {
      try {
        setLoading(true);
        setError("");

        const params: Record<string, string | number> = {
          page,
          page_size: pageSize,
          sort_by: sortBy,
          sort_order: sortOrder,
        };

        if (status) {
          params.status = status;
        }

        if (taskType) {
          params.task_type = taskType;
        }

        if (priority) {
          params.priority = priority;
        }

        if (search) {
          params.search = search;
        }

        const response = await api.get<WorkAssignment[]>(
          "/assignments/assigned",
          {
            params,
            signal,
          }
        );

        setAssignments(response.data);
      } catch (err: unknown) {
        if (signal.aborted) return;

        console.error("Failed to fetch assignments:", err);
        if (axios.isAxiosError(err) && !err.response) {
          setError("We couldn’t reach the server. Check your connection and try again.");
        } else if (axios.isAxiosError(err) && err.response?.status === 401) {
          setError("Your session has expired. Sign in again to view your assignments.");
        } else if (axios.isAxiosError(err) && err.response?.status === 403) {
          setError("Your volunteer account does not have access to assignments yet.");
        } else {
          setError("Unable to load your assignments. Please try again.");
        }
      } finally {
        if (!signal.aborted) {
          setLoading(false);
        }
      }
    },
    [
      page,
      pageSize,
      status,
      taskType,
      priority,
      search,
      sortBy,
      sortOrder,
      refreshKey,
    ]
  );

  useEffect(() => {
    const controller = new AbortController();

    fetchAssignments(controller.signal);

    return () => controller.abort();
  }, [fetchAssignments]);

  // Reset pagination whenever filters change.
  function updateStatus(value: StatusFilter) {
    setStatus(value);
    setPage(1);
  }

  function updateTaskType(value: string) {
    setTaskType(value);
    setPage(1);
  }

  function updatePriority(value: string) {
    setPriority(value);
    setPage(1);
  }

  function clearFilters() {
    setStatus("");
    setTaskType("");
    setPriority("");
    setSearchInput("");
    setSearch("");
    setSortBy("created_at");
    setSortOrder("desc");
    setPage(1);
  }

  function toggleSort() {
    setSortOrder(prev => prev === "desc" ? "asc" : "desc");
  }

  const hasFilters =
    Boolean(status) ||
    Boolean(taskType) ||
    Boolean(priority) ||
    Boolean(search) ||
    Boolean(searchInput);

  // Counts refer only to the currently fetched page.
  const pageStats = {
    total: assignments.length,
    accepted: assignments.filter(a => a.status === "accepted").length,
    inProgress: assignments.filter(a => a.status === "in_progress").length,
    completed: assignments.filter(a => a.status === "completed").length,
  };

  return (
    <div className="space-y-6">

      {/* Header */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#101d43]">
            My Assignments
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Manage your tasks and track your contribution to the community.
          </p>
        </div>

        <button
          onClick={() => setRefreshKey(prev => prev + 1)}
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
        >
          <RefreshCw size={16} className={loading ? "animate-spin" : ""} />
          Refresh
        </button>
      </div>

      {/* Summary cards */}
      <div className="grid grid-cols-2 gap-3 xl:grid-cols-4">

        <SummaryCard
          label="On this page"
          value={pageStats.total}
          icon={ClipboardList}
          color="indigo"
        />

        <SummaryCard
          label="Accepted"
          value={pageStats.accepted}
          icon={CircleDot}
          color="blue"
        />

        <SummaryCard
          label="In Progress"
          value={pageStats.inProgress}
          icon={Clock3}
          color="amber"
        />

        <SummaryCard
          label="Completed"
          value={pageStats.completed}
          icon={CheckCircle2}
          color="emerald"
        />

      </div>

      {/* Status filters */}
      <div className="rounded-2xl border border-slate-200 bg-white p-4 sm:p-5">

        <div className="mb-4 flex items-center justify-between">
          <h2 className="font-semibold text-[#101d43]">
            Your assignments
          </h2>

          {hasFilters && (
            <button
              onClick={clearFilters}
              className="text-xs font-semibold text-indigo-600 hover:text-indigo-700"
            >
              Clear filters
            </button>
          )}
        </div>

        <div className="flex gap-2 overflow-x-auto pb-2">
          {STATUS_OPTIONS.map(option => (
            <button
              key={option.value}
              onClick={() => updateStatus(option.value)}
              className={`shrink-0 rounded-xl px-4 py-2 text-sm font-medium transition ${
                status === option.value
                  ? "bg-indigo-600 text-white shadow-sm shadow-indigo-200"
                  : "bg-slate-100 text-slate-600 hover:bg-slate-200"
              }`}
            >
              {option.label}
            </button>
          ))}
        </div>

        {/* Search */}
        <div className="relative mt-4">
          <Search
            size={18}
            className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400"
          />

          <input
            value={searchInput}
            onChange={e => setSearchInput(e.target.value)}
            placeholder="Search your assignments..."
            className={`${inputStyle} pl-10`}
          />
        </div>

        {/* Advanced filters */}
        <div className="mt-4 flex items-center gap-2 text-sm font-semibold text-[#101d43]">
          <Filter size={16} />
          Refine assignments
        </div>

        <div className="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">

          <select
            value={taskType}
            onChange={e => updateTaskType(e.target.value)}
            className={inputStyle}
          >
            <option value="">All task types</option>
            {TASK_TYPES.map(type => (
              <option key={type} value={type}>
                {formatLabel(type)}
              </option>
            ))}
          </select>

          <select
            value={priority}
            onChange={e => updatePriority(e.target.value)}
            className={inputStyle}
          >
            <option value="">All priorities</option>
            {PRIORITIES.map(value => (
              <option key={value} value={value}>
                {formatLabel(value)}
              </option>
            ))}
          </select>

          <button
            onClick={toggleSort}
            className={`${inputStyle} flex items-center justify-between text-left`}
          >
            <span>
              {sortOrder === "desc" ? "Newest first" : "Oldest first"}
            </span>
            <ArrowUpDown size={16} className="text-slate-500" />
          </button>

        </div>
      </div>

      {/* Results */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="font-semibold text-[#101d43]">
            Assignment list
          </h2>

          <p className="mt-1 text-xs text-slate-500">
            Page {page} · {assignments.length} results
          </p>
        </div>
      </div>

      {/* Loading */}
      {loading && (
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {[1, 2, 3, 4, 5, 6].map(i => (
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
          <h3 className="mt-2 font-semibold text-red-900">Couldn’t load assignments</h3>
          <p className="mx-auto mt-1 max-w-xl text-sm text-red-800">{error}</p>
          <div className="mt-4 flex flex-wrap justify-center gap-3">
            <button
              onClick={() => setRefreshKey(prev => prev + 1)}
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
      {!loading && !error && assignments.length === 0 && (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white px-5 py-14 text-center">

          <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-600">
            <ClipboardList size={27} />
          </div>

          <h3 className="mt-4 font-semibold text-[#101d43]">
            {hasFilters ? "No matching assignments" : "No assignments yet"}
          </h3>

          <p className="mx-auto mt-1 max-w-sm text-sm text-slate-500">
            {hasFilters
              ? "Try adjusting your filters to find your assignments."
              : "You haven't received any assignments yet. Explore available tasks and start contributing."}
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
      {!loading && !error && assignments.length > 0 && (
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">

          {assignments.map(assignment => {
            const StatusIcon = getStatusIcon(assignment.status);

            return (
              <Link
                key={assignment.id}
                to={`/volunteer/assignments/${assignment.id}`}
                className="flex flex-col rounded-2xl border border-slate-200 bg-white p-5 transition hover:-translate-y-0.5 hover:border-indigo-200 hover:shadow-lg hover:shadow-indigo-900/5"
                aria-label={`View assignment ${assignment.title}`}
              >

                {/* Badges */}
                <div className="flex items-center justify-between gap-2">
                  <span className="rounded-lg bg-slate-100 px-2.5 py-1 text-[11px] font-semibold tracking-wide text-slate-600">
                    {formatLabel(assignment.task_type)}
                  </span>

                  <span
                    className={`rounded-lg px-2.5 py-1 text-[11px] font-bold ${
                      priorityStyles[assignment.priority]
                    }`}
                  >
                    {formatLabel(assignment.priority)}
                  </span>
                </div>

                {/* Title */}
                <h3 className="mt-4 line-clamp-2 font-semibold leading-6 text-[#101d43]">
                  {assignment.title}
                </h3>

                {/* Metadata */}
                <div className="mt-4 space-y-2 text-xs text-slate-500">

                  <div className="flex items-center gap-2">
                    <ClipboardList size={15} />
                    Assignment #{assignment.id}
                  </div>

                  <div className="flex items-center gap-2">
                    <ClipboardList size={15} />
                    Report #{assignment.report_id}
                  </div>

                  <div className="flex items-center gap-2">
                    <Clock3 size={15} />
                    Created {formatDate(assignment.created_at)}
                  </div>

                </div>

                {/* Status */}
                <div className="mt-auto border-t border-slate-100 pt-4 mt-5">

                  <div className="flex items-center justify-between gap-2">
                    <div className="flex items-center gap-2 text-xs font-medium text-slate-500">
                      <StatusIcon size={15} />
                      Current status
                    </div>

                    <span
                      className={`rounded-lg px-2.5 py-1 text-[11px] font-bold ${
                        statusStyles[assignment.status]
                      }`}
                    >
                      {formatLabel(assignment.status)}
                    </span>
                  </div>

                </div>

              </Link>
            );
          })}

        </div>
      )}

      {/* Pagination */}
      {!loading && !error && (
        <div className="flex items-center justify-between border-t border-slate-200 pt-5">

          <p className="text-xs text-slate-500">
            Page {page}
          </p>

          <div className="flex items-center gap-2">

            <button
              disabled={page === 1}
              onClick={() => setPage(p => p - 1)}
              className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-white disabled:cursor-not-allowed disabled:opacity-40"
              aria-label="Previous page"
            >
              <ChevronLeft size={18} />
            </button>

            <button
              disabled={assignments.length < pageSize}
              onClick={() => setPage(p => p + 1)}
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

// Summary card
function SummaryCard({
  label,
  value,
  icon: Icon,
  color,
}: {
  label: string;
  value: number;
  icon: React.ElementType;
  color: "indigo" | "blue" | "amber" | "emerald";
}) {
  const colors = {
    indigo: "bg-indigo-50 text-indigo-600",
    blue: "bg-blue-50 text-blue-600",
    amber: "bg-amber-50 text-amber-600",
    emerald: "bg-emerald-50 text-emerald-600",
  };

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-4 sm:p-5">
      <div className="flex items-center justify-between gap-2">
        <p className="text-xs font-medium text-slate-500 sm:text-sm">
          {label}
        </p>

        <div className={`rounded-xl p-2 ${colors[color]}`}>
          <Icon size={18} />
        </div>
      </div>

      <p className="mt-3 text-2xl font-bold text-[#101d43]">
        {value}
      </p>
    </div>
  );
}
