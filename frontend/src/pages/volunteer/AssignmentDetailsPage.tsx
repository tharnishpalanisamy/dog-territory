import { useCallback, useEffect, useState } from "react";
import axios from "axios";
import { Link, useLocation, useParams } from "react-router-dom";
import {
  AlertCircle,
  ArrowLeft,
  CalendarDays,
  CheckCircle2,
  Clock3,
  FileText,
  MapPin,
  PawPrint,
  RefreshCw,
  Hand,
} from "lucide-react";
import api from "../../lib/api";

type AssignmentStatus = "open" | "assigned" | "accepted" | "in_progress" | "completed" | "cancelled";
type AssignmentPriority = "low" | "normal" | "high" | "urgent";

interface AssignmentDetail {
  id: number;
  report_id: number;
  title: string;
  description: string | null;
  task_type: string;
  priority: AssignmentPriority;
  status: AssignmentStatus;
  assigned_to: number | null;
  assigned_by: number | null;
  created_at: string;
  accepted_at: string | null;
  completed_at: string | null;
  report: {
    id: number;
    report_type: string;
    description: string | null;
    state: string;
    district: string;
    pincode: string;
    area_name: string;
    landmark: string;
    dog: {
      id: number;
      dog_code: string;
      estimated_age: number | null;
      color: string | null;
      status: string;
      vaccination_status: string;
      is_sterilized: boolean | null;
      area_name: string;
      image_url: string | null;
    } | null;
  };
}

interface AssignmentUpdate {
  id: number;
  update_type: string;
  description: string;
  created_at: string;
}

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

function label(value: string) {
  return value.replaceAll("_", " ").toLowerCase().replace(/\b\w/g, (char) => char.toUpperCase());
}

function date(value: string | null) {
  if (!value) return "Not yet";
  const parsed = new Date(value);
  return Number.isNaN(parsed.getTime()) ? "Not available" : parsed.toLocaleString("en-IN", {
    day: "numeric", month: "long", year: "numeric", hour: "numeric", minute: "2-digit",
  });
}

export default function AssignmentDetailsPage() {
  const { id } = useParams();
  const location = useLocation();
  const isAvailableTask = new URLSearchParams(location.search).get("from") === "available";
  const [assignment, setAssignment] = useState<AssignmentDetail | null>(null);
  const [updates, setUpdates] = useState<AssignmentUpdate[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);
  const [claiming, setClaiming] = useState(false);
  const [claimError, setClaimError] = useState("");
  const [claimed, setClaimed] = useState(false);

  const fetchDetail = useCallback(async (signal: AbortSignal) => {
    if (!id || !/^\d+$/.test(id)) {
      setError("This assignment link is invalid.");
      setLoading(false);
      return;
    }
    setLoading(true);
    setError("");
    try {
      const [detailResponse, updatesResponse] = await Promise.all([
        api.get<AssignmentDetail>(`/assignments/${id}`, { signal }),
        api.get<AssignmentUpdate[]>(`/assignments/${id}/updates`, { signal }),
      ]);
      setAssignment(detailResponse.data);
      setUpdates(updatesResponse.data);
    } catch (err: unknown) {
      if (signal.aborted) return;
      console.error("Failed to fetch assignment details:", err);
      setAssignment(null);
      setUpdates([]);
      if (axios.isAxiosError(err) && !err.response) setError("We couldn’t reach the server. Check your connection and try again.");
      else if (axios.isAxiosError(err) && err.response?.status === 401) setError("Your session has expired. Sign in again to view this assignment.");
      else if (axios.isAxiosError(err) && err.response?.status === 403) setError("You don’t have access to this assignment.");
      else if (axios.isAxiosError(err) && err.response?.status === 404) setError("This assignment could not be found. It may have been removed.");
      else setError("Unable to load assignment details. Please try again.");
    } finally {
      if (!signal.aborted) setLoading(false);
    }
  }, [id, refreshKey]);

  async function claimAssignment() {
    if (!id) return;
    setClaiming(true);
    setClaimError("");
    try {
      await api.patch(`/assignments/${id}/claim`);
      setClaimed(true);
      setRefreshKey((key) => key + 1);
    } catch (err: unknown) {
      console.error("Failed to claim assignment:", err);
      if (axios.isAxiosError(err) && err.response?.status === 409) {
        setClaimError("This task was just claimed by another volunteer. Refresh the available tasks to see the latest list.");
      } else if (axios.isAxiosError(err) && err.response?.status === 403) {
        setClaimError("Your approved volunteer profile does not serve this task’s service area.");
      } else if (axios.isAxiosError(err) && !err.response) {
        setClaimError("We couldn’t reach the server. Check your connection and try again.");
      } else {
        setClaimError("This task could not be claimed. It may no longer be available.");
      }
    } finally {
      setClaiming(false);
    }
  }

  useEffect(() => {
    const controller = new AbortController();
    void fetchDetail(controller.signal);
    return () => controller.abort();
  }, [fetchDetail]);

  return (
    <div className="space-y-6">
      <Link to={isAvailableTask ? "/volunteer/tasks" : "/volunteer/assignments"} className="inline-flex items-center gap-2 text-sm font-medium text-slate-500 transition hover:text-indigo-600">
        <ArrowLeft size={16} /> {isAvailableTask ? "Back to available tasks" : "Back to my assignments"}
      </Link>

      {loading && <div className="grid gap-4 lg:grid-cols-[1.4fr_1fr]"><div className="h-72 animate-pulse rounded-2xl border border-slate-200 bg-white"/><div className="h-72 animate-pulse rounded-2xl border border-slate-200 bg-white"/></div>}

      {!loading && error && (
        <div className="rounded-2xl border border-red-100 bg-red-50 p-8 text-center">
          <AlertCircle size={28} className="mx-auto text-red-500" />
          <h1 className="mt-3 text-lg font-semibold text-[#101d43]">Assignment unavailable</h1>
          <p className="mt-2 text-sm text-red-700">{error}</p>
          <div className="mt-5 flex justify-center gap-3">
            <button onClick={() => setRefreshKey((key) => key + 1)} className="inline-flex items-center gap-2 rounded-xl bg-white px-4 py-2.5 text-sm font-semibold text-red-700 shadow-sm"><RefreshCw size={15}/> Try again</button>
            <Link to={isAvailableTask ? "/volunteer/tasks" : "/volunteer/assignments"} className="rounded-xl px-4 py-2.5 text-sm font-semibold text-slate-700">Return to list</Link>
          </div>
        </div>
      )}

      {!loading && !error && assignment && (
        <>
          <header className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <p className="text-xs font-bold tracking-[1.5px] text-indigo-500">ASSIGNMENT DETAILS</p>
              <h1 className="mt-2 text-2xl font-bold tracking-tight text-[#101d43]">{assignment.title}</h1>
              <p className="mt-1 text-sm text-slate-500">Assignment #{assignment.id} · Report #{assignment.report_id}</p>
            </div>
            <div className="flex flex-wrap gap-2">
              <span className={`rounded-lg px-3 py-1.5 text-xs font-bold ${statusStyles[assignment.status]}`}>{label(assignment.status)}</span>
              <span className={`rounded-lg px-3 py-1.5 text-xs font-bold ${priorityStyles[assignment.priority]}`}>{label(assignment.priority)} priority</span>
            </div>
          </header>

          {isAvailableTask && assignment.assigned_to === null && assignment.status === "open" && (
            <section className="rounded-2xl border border-indigo-100 bg-indigo-50/70 p-5 sm:flex sm:items-center sm:justify-between sm:gap-5">
              <div>
                <h2 className="font-semibold text-[#101d43]">Ready to help with this task?</h2>
                <p className="mt-1 text-sm text-slate-600">Claiming this assignment adds it to your assignments and marks it as accepted.</p>
              </div>
              <button onClick={() => void claimAssignment()} disabled={claiming || claimed} className="mt-4 inline-flex shrink-0 items-center justify-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60 sm:mt-0">
                <Hand size={16} /> {claiming ? "Claiming…" : claimed ? "Claimed" : "Claim assignment"}
              </button>
            </section>
          )}

          {claimError && <div role="alert" className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">{claimError}</div>}
          {claimed && <div role="status" className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm font-medium text-emerald-800">Assignment claimed. It is now in your assignments.</div>}

          <div className="grid gap-4 lg:grid-cols-[1.35fr_1fr]">
            <section className="space-y-4">
              <article className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6">
                <div className="flex items-center gap-3"><span className="rounded-xl bg-indigo-50 p-2.5 text-indigo-600"><FileText size={19}/></span><div><h2 className="font-semibold text-[#101d43]">Task information</h2><p className="text-xs text-slate-500">What needs to be done</p></div></div>
                <div className="mt-5 grid gap-4 sm:grid-cols-2">
                  <Info label="Task type" value={label(assignment.task_type)} />
                  <Info label="Current status" value={label(assignment.status)} />
                  <Info label="Created" value={date(assignment.created_at)} />
                  <Info label="Accepted" value={date(assignment.accepted_at)} />
                  <Info label="Completed" value={date(assignment.completed_at)} />
                </div>
                <div className="mt-5 border-t border-slate-100 pt-4"><p className="text-[11px] font-bold tracking-wide text-slate-400">INSTRUCTIONS</p><p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-slate-600">{assignment.description || "No additional instructions were provided."}</p></div>
              </article>

              <article className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6">
                <div className="flex items-center gap-3"><span className="rounded-xl bg-emerald-50 p-2.5 text-emerald-600"><Clock3 size={19}/></span><div><h2 className="font-semibold text-[#101d43]">Activity</h2><p className="text-xs text-slate-500">Updates on this assignment</p></div></div>
                  {updates.length ? <div className="mt-5 space-y-4">{updates.map((update) => <div key={update.id} className="flex gap-3 border-l-2 border-indigo-100 pl-4"><span className="mt-1 rounded-full bg-indigo-50 p-1.5 text-indigo-600"><CheckCircle2 size={14}/></span><div className="min-w-0"><div className="flex flex-wrap items-center gap-x-2 gap-y-1"><p className="text-sm font-semibold text-[#101d43]">{label(update.update_type)}</p><time className="text-xs text-slate-400">{date(update.created_at)}</time></div><p className="mt-1 whitespace-pre-wrap text-sm leading-5 text-slate-600">{update.description}</p></div></div>)}</div> : <div className="mt-5 rounded-xl bg-slate-50 px-4 py-6 text-center text-sm text-slate-500">No activity updates have been added yet.</div>}
              </article>
            </section>

            <aside className="space-y-4">
              <article className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6">
                <div className="flex items-center gap-3"><span className="rounded-xl bg-rose-50 p-2.5 text-rose-500"><PawPrint size={19}/></span><div><h2 className="font-semibold text-[#101d43]">Related report</h2><p className="text-xs text-slate-500">Report #{assignment.report.id}</p></div></div>
                <div className="mt-5 space-y-4">
                  <Info label="Report type" value={label(assignment.report.report_type)} />
                  {assignment.report.dog && <Info label="Dog" value={`${assignment.report.dog.dog_code}${assignment.report.dog.color ? ` · ${assignment.report.dog.color}` : ""}`} />}
                  <div className="rounded-xl bg-slate-50 p-4"><div className="flex items-start gap-2 text-slate-500"><MapPin size={16} className="mt-0.5 shrink-0 text-indigo-500"/><div><p className="text-sm font-semibold text-[#101d43]">{assignment.report.landmark}</p><p className="mt-1 text-xs">{assignment.report.area_name}, {assignment.report.district}, {assignment.report.state} · PIN {assignment.report.pincode}</p></div></div></div>
                  <div><p className="text-[11px] font-bold tracking-wide text-slate-400">REPORT DESCRIPTION</p><p className="mt-2 text-sm leading-6 text-slate-600">{assignment.report.description || "No report description was provided."}</p></div>
                </div>
              </article>
              <div className="rounded-2xl border border-indigo-100 bg-indigo-50/70 p-5"><div className="flex items-center gap-2 text-indigo-600"><CalendarDays size={17}/><h2 className="text-sm font-semibold">Keep your progress updated</h2></div><p className="mt-2 text-sm leading-5 text-slate-600">Assignment status and field updates help your community coordinate care.</p></div>
            </aside>
          </div>
        </>
      )}
    </div>
  );
}

function Info({ label: title, value }: { label: string; value: string }) {
  return <div className="min-w-0"><p className="text-[11px] font-bold tracking-wide text-slate-400">{title.toUpperCase()}</p><p className="mt-1 break-words text-sm font-medium text-slate-700">{value}</p></div>;
}
