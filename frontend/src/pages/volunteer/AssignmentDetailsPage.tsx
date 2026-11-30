import { useCallback, useEffect, useState, type FormEvent } from "react";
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
  Plus,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";
import api from "../../lib/api";

const UPDATES_PER_PAGE = 5;

type AssignmentStatus =
  | "open"
  | "assigned"
  | "accepted"
  | "in_progress"
  | "completed"
  | "cancelled";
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
  assignment_id: number;
  update_type: string;
  description: string;
  created_at: string;
}

type UpdateType = "progress" | "note" | "issue" | "location";
type MedicalRequest = { id: number; issue_type: string; severity: string; description: string; additional_notes: string | null; image_references: string[]; status: "pending" | "approved" | "rejected"; review_notes: string | null; created_at: string; medical_assignment_id: number | null };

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
  return value
    .replaceAll("_", " ")
    .toLowerCase()
    .replace(/\b\w/g, (char) => char.toUpperCase());
}

function date(value: string | null) {
  if (!value) return "Not yet";
  const parsed = new Date(value);
  return Number.isNaN(parsed.getTime())
    ? "Not available"
    : parsed.toLocaleString("en-IN", {
        day: "numeric",
        month: "long",
        year: "numeric",
        hour: "numeric",
        minute: "2-digit",
      });
}

export default function AssignmentDetailsPage() {
  const { id } = useParams();
  const location = useLocation();
  const isAvailableTask =
    location.pathname.startsWith("/volunteer/tasks/") ||
    new URLSearchParams(location.search).get("from") === "available";
  const [assignment, setAssignment] = useState<AssignmentDetail | null>(null);
  const [updates, setUpdates] = useState<AssignmentUpdate[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);
  const [claiming, setClaiming] = useState(false);
  const [claimError, setClaimError] = useState("");
  const [claimed, setClaimed] = useState(false);
  const [updatesPage, setUpdatesPage] = useState(0);
  const [hasNextUpdatesPage, setHasNextUpdatesPage] = useState(false);
  const [showUpdateForm, setShowUpdateForm] = useState(false);
  const [newUpdateType, setNewUpdateType] = useState<UpdateType>("progress");
  const [newUpdateDescription, setNewUpdateDescription] = useState("");
  const [savingUpdate, setSavingUpdate] = useState(false);
  const [updateError, setUpdateError] = useState("");
  const [medicalRequest, setMedicalRequest] = useState<MedicalRequest | null>(null);
  const [showMedicalForm, setShowMedicalForm] = useState(false);
  const [medicalIssue, setMedicalIssue] = useState("injury");
  const [medicalSeverity, setMedicalSeverity] = useState("medium");
  const [medicalDescription, setMedicalDescription] = useState("");
  const [medicalNotes, setMedicalNotes] = useState("");
  const [medicalImages, setMedicalImages] = useState<File[]>([]);
  const [medicalError, setMedicalError] = useState("");
  const [medicalSaving, setMedicalSaving] = useState(false);
  const [completionNote, setCompletionNote] = useState("");
  const [completionError, setCompletionError] = useState("");

  const fetchDetail = useCallback(
    async (signal: AbortSignal) => {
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
          api.get<AssignmentUpdate[]>("/assignment-updates/", {
            params: {
              assignment_id: id,
              limit: UPDATES_PER_PAGE,
              offset: updatesPage * UPDATES_PER_PAGE,
            },
            signal,
          }),
        ]);
        setAssignment(detailResponse.data);
        setUpdates(updatesResponse.data);
        setHasNextUpdatesPage(updatesResponse.data.length === UPDATES_PER_PAGE);
        // Keep assignment details available when an older API deployment does
        // not yet expose the medical request endpoint.
        try {
          const medicalResponse = await api.get<MedicalRequest | null>(
            `/medical-assistance-requests/assignments/${id}`,
            { signal },
          );
          setMedicalRequest(medicalResponse.data);
        } catch (medicalError: unknown) {
          if (signal.aborted) return;
          if (axios.isAxiosError(medicalError) && !medicalError.response) {
            console.warn("Medical assistance endpoint is unavailable:", medicalError.message);
          }
          setMedicalRequest(null);
        }
      } catch (err: unknown) {
        if (signal.aborted) return;
        console.error("Failed to fetch assignment details:", err);
        setAssignment(null);
        setUpdates([]);
        if (axios.isAxiosError(err) && !err.response)
          setError(
            "We couldn’t reach the server. Check your connection and try again.",
          );
        else if (axios.isAxiosError(err) && err.response?.status === 401)
          setError(
            "Your session has expired. Sign in again to view this assignment.",
          );
        else if (axios.isAxiosError(err) && err.response?.status === 403)
          setError("You don’t have access to this assignment.");
        else if (axios.isAxiosError(err) && err.response?.status === 404)
          setError(
            "This assignment could not be found. It may have been removed.",
          );
        else setError("Unable to load assignment details. Please try again.");
      } finally {
        if (!signal.aborted) setLoading(false);
      }
    },
    [id, refreshKey, updatesPage],
  );

  async function addUpdate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!id || !newUpdateDescription.trim()) return;
    setSavingUpdate(true);
    setUpdateError("");
    try {
      await api.post("/assignment-updates/", {
        assignment_id: Number(id),
        update_type: newUpdateType,
        description: newUpdateDescription.trim(),
      });
      setNewUpdateDescription("");
      setShowUpdateForm(false);
      setUpdatesPage(0);
      setRefreshKey((key) => key + 1);
    } catch (err: unknown) {
      console.error("Failed to add assignment update:", err);
      setUpdateError(
        axios.isAxiosError(err) && err.response?.status === 403
          ? "You do not have permission to add updates to this assignment."
          : "Unable to add this update. Please try again.",
      );
    } finally {
      setSavingUpdate(false);
    }
  }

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
        setClaimError(
          "This task was just claimed by another volunteer. Refresh the available tasks to see the latest list.",
        );
      } else if (axios.isAxiosError(err) && err.response?.status === 403) {
        setClaimError(
          "Your approved volunteer profile does not serve this task’s service area.",
        );
      } else if (axios.isAxiosError(err) && !err.response) {
        setClaimError(
          "We couldn’t reach the server. Check your connection and try again.",
        );
      } else {
        setClaimError(
          "This task could not be claimed. It may no longer be available.",
        );
      }
    } finally {
      setClaiming(false);
    }
  }

  async function submitMedicalRequest(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!id) return;
    setMedicalSaving(true); setMedicalError("");
    try {
      const form = new FormData();
      form.append("issue_type", medicalIssue); form.append("severity", medicalSeverity);
      form.append("description", medicalDescription.trim());
      if (medicalNotes.trim()) form.append("additional_notes", medicalNotes.trim());
      medicalImages.forEach((image) => form.append("images", image));
      await api.post(`/medical-assistance-requests/assignments/${id}`, form);
      setShowMedicalForm(false); setMedicalDescription(""); setMedicalNotes(""); setMedicalImages([]);
      setRefreshKey((key) => key + 1);
    } catch (err: unknown) {
      setMedicalError(axios.isAxiosError(err) ? String(err.response?.data?.detail ?? "Unable to submit the medical request.") : "Unable to submit the medical request.");
    } finally { setMedicalSaving(false); }
  }

  async function completeTask() {
    if (!id || !completionNote.trim()) return;
    setCompletionError("");
    try {
      await api.patch(`/assignments/${id}/status`, { status: "completed", completion_note: completionNote.trim() });
      setCompletionNote(""); setRefreshKey((key) => key + 1);
    } catch (err: unknown) {
      setCompletionError(axios.isAxiosError(err) ? String(err.response?.data?.detail ?? "Unable to complete this assignment.") : "Unable to complete this assignment.");
    }
  }

  useEffect(() => {
    const controller = new AbortController();
    void fetchDetail(controller.signal);
    return () => controller.abort();
  }, [fetchDetail]);

  return (
    <div className="space-y-6">
      <Link
        to={isAvailableTask ? "/volunteer/tasks" : "/volunteer/assignments"}
        className="inline-flex items-center gap-2 text-sm font-medium text-slate-500 transition hover:text-indigo-600"
      >
        <ArrowLeft size={16} />{" "}
        {isAvailableTask ? "Back to available tasks" : "Back to my assignments"}
      </Link>

      {loading && (
        <div className="grid gap-4 lg:grid-cols-[1.4fr_1fr]">
          <div className="h-72 animate-pulse rounded-2xl border border-slate-200 bg-white" />
          <div className="h-72 animate-pulse rounded-2xl border border-slate-200 bg-white" />
        </div>
      )}

      {!loading && error && (
        <div className="rounded-2xl border border-red-100 bg-red-50 p-8 text-center">
          <AlertCircle size={28} className="mx-auto text-red-500" />
          <h1 className="mt-3 text-lg font-semibold text-[#101d43]">
            Assignment unavailable
          </h1>
          <p className="mt-2 text-sm text-red-700">{error}</p>
          <div className="mt-5 flex justify-center gap-3">
            <button
              onClick={() => setRefreshKey((key) => key + 1)}
              className="inline-flex items-center gap-2 rounded-xl bg-white px-4 py-2.5 text-sm font-semibold text-red-700 shadow-sm"
            >
              <RefreshCw size={15} /> Try again
            </button>
            <Link
              to={
                isAvailableTask ? "/volunteer/tasks" : "/volunteer/assignments"
              }
              className="rounded-xl px-4 py-2.5 text-sm font-semibold text-slate-700"
            >
              Return to list
            </Link>
          </div>
        </div>
      )}

      {!loading && !error && assignment && (
        <>
          <header className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <p className="text-xs font-bold tracking-[1.5px] text-indigo-500">
                ASSIGNMENT DETAILS
              </p>
              <h1 className="mt-2 text-2xl font-bold tracking-tight text-[#101d43]">
                {assignment.title}
              </h1>
              <p className="mt-1 text-sm text-slate-500">
                Assignment #{assignment.id} · Report #{assignment.report_id}
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <span
                className={`rounded-lg px-3 py-1.5 text-xs font-bold ${statusStyles[assignment.status]}`}
              >
                {label(assignment.status)}
              </span>
              <span
                className={`rounded-lg px-3 py-1.5 text-xs font-bold ${priorityStyles[assignment.priority]}`}
              >
                {label(assignment.priority)} priority
              </span>
            </div>
          </header>

          {isAvailableTask &&
            assignment.assigned_to === null &&
            assignment.status === "open" && (
              <section className="rounded-2xl border border-indigo-100 bg-indigo-50/70 p-5 sm:flex sm:items-center sm:justify-between sm:gap-5">
                <div>
                  <h2 className="font-semibold text-[#101d43]">
                    Ready to help with this task?
                  </h2>
                  <p className="mt-1 text-sm text-slate-600">
                    Claiming this assignment adds it to your assignments and
                    marks it as accepted.
                  </p>
                </div>
                <button
                  onClick={() => void claimAssignment()}
                  disabled={claiming || claimed}
                  className="mt-4 inline-flex shrink-0 items-center justify-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60 sm:mt-0"
                >
                  <Hand size={16} />{" "}
                  {claiming
                    ? "Claiming…"
                    : claimed
                      ? "Claimed"
                      : "Claim assignment"}
                </button>
              </section>
            )}

          {claimError && (
            <div
              role="alert"
              className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800"
            >
              {claimError}
            </div>
          )}
          {claimed && (
            <div
              role="status"
              className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm font-medium text-emerald-800"
            >
              Assignment claimed. It is now in your assignments.
            </div>
          )}

          {assignment.assigned_to !== null && assignment.status !== "completed" && assignment.status !== "cancelled" && (
            <section className="flex flex-wrap items-end gap-3 rounded-2xl border border-slate-200 bg-white p-4">
              <label className="min-w-64 flex-1 text-xs font-semibold text-slate-600">Completion note
                <input value={completionNote} onChange={(event) => setCompletionNote(event.target.value)} maxLength={2000} placeholder="Summarize the completed work" className="mt-1.5 block w-full rounded-lg border border-slate-200 px-3 py-2 text-sm" />
              </label>
              <button type="button" onClick={() => void completeTask()} disabled={!completionNote.trim()} className="rounded-lg bg-emerald-600 px-4 py-2.5 text-sm font-semibold text-white disabled:opacity-50">Complete task</button>
              {completionError && <p role="alert" className="w-full text-sm text-red-700">{completionError}</p>}
            </section>
          )}

          <div className="grid gap-4 lg:grid-cols-[1.35fr_1fr]">
            <section className="space-y-4">
              <article className="rounded-2xl border border-rose-100 bg-white p-5 sm:p-6">
                <div className="flex items-center justify-between gap-3">
                  <div><h2 className="font-semibold text-[#101d43]">Medical assistance</h2><p className="text-xs text-slate-500">Track care requests linked to this task</p></div>
                  {!medicalRequest && assignment.assigned_to !== null && assignment.status !== "cancelled" && <button type="button" onClick={() => setShowMedicalForm((show) => !show)} className="rounded-lg bg-rose-600 px-3 py-2 text-xs font-semibold text-white">Request assistance</button>}
                </div>
                {medicalRequest ? <div className="mt-4 space-y-2 text-sm">
                  <div className="flex flex-wrap items-center gap-2"><span className="font-semibold">{label(medicalRequest.issue_type)}</span><span className={`rounded-full px-2.5 py-1 text-xs font-bold ${medicalRequest.severity === "critical" ? "bg-red-100 text-red-800" : "bg-amber-50 text-amber-800"}`}>{label(medicalRequest.severity)}</span><span className="rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-bold text-indigo-700">{label(medicalRequest.status)}</span></div>
                  <p className="whitespace-pre-wrap text-slate-600">{medicalRequest.description}</p><p className="text-xs text-slate-400">Submitted {date(medicalRequest.created_at)}</p>
                  {medicalRequest.review_notes && <p className="rounded-lg bg-slate-50 p-3 text-slate-600"><strong>Review notes: </strong>{medicalRequest.review_notes}</p>}
                  {medicalRequest.image_references.map((image) => <a className="mr-3 text-indigo-600 underline" key={image} href={image.startsWith("/") ? `${window.location.protocol}//${window.location.hostname}:8000${image}` : image} target="_blank" rel="noreferrer">View image</a>)}
                  {medicalRequest.medical_assignment_id && <p className="font-medium text-emerald-700">Medical assignment #{medicalRequest.medical_assignment_id} created</p>}
                </div> : <p className="mt-4 text-sm text-slate-500">No medical assistance request has been submitted.</p>}
                {showMedicalForm && <form onSubmit={(event) => void submitMedicalRequest(event)} className="mt-4 space-y-3 border-t border-slate-100 pt-4">
                  <div className="grid gap-3 sm:grid-cols-2"><label className="text-xs font-semibold text-slate-600">Issue type<select value={medicalIssue} onChange={(event) => setMedicalIssue(event.target.value)} className="mt-1 block w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"><option value="injury">Injury</option><option value="infection">Infection</option><option value="illness">Illness</option><option value="wound">Wound</option><option value="other">Other</option></select></label>
                  <label className="text-xs font-semibold text-slate-600">Severity<select value={medicalSeverity} onChange={(event) => setMedicalSeverity(event.target.value)} className="mt-1 block w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"><option value="low">Low</option><option value="medium">Medium</option><option value="high">High</option><option value="critical">Critical</option></select></label></div>
                  <label className="block text-xs font-semibold text-slate-600">Description<textarea required value={medicalDescription} onChange={(event) => setMedicalDescription(event.target.value)} rows={3} maxLength={10000} className="mt-1 block w-full rounded-lg border border-slate-200 px-3 py-2 text-sm" /></label>
                  <label className="block text-xs font-semibold text-slate-600">Supporting images (optional, up to 8)<input type="file" accept="image/png,image/jpeg,image/webp" multiple onChange={(event) => setMedicalImages(Array.from(event.target.files ?? []).slice(0, 8))} className="mt-1 block w-full rounded-lg border border-slate-200 px-3 py-2 text-sm" />{medicalImages.length > 0 && <span className="mt-1 block font-normal">{medicalImages.map((file) => file.name).join(", ")}</span>}</label>
                  <label className="block text-xs font-semibold text-slate-600">Additional notes<textarea value={medicalNotes} onChange={(event) => setMedicalNotes(event.target.value)} rows={2} className="mt-1 block w-full rounded-lg border border-slate-200 px-3 py-2 text-sm" /></label>
                  {medicalError && <p role="alert" className="text-sm text-red-700">{medicalError}</p>}
                  <div className="flex justify-end gap-2"><button type="button" onClick={() => setShowMedicalForm(false)} className="px-3 py-2 text-xs font-semibold text-slate-600">Cancel</button><button disabled={medicalSaving || !medicalDescription.trim()} className="rounded-lg bg-rose-600 px-3 py-2 text-xs font-semibold text-white disabled:opacity-50">{medicalSaving ? "Submitting…" : "Submit request"}</button></div>
                </form>}
              </article>
              <article className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6">
                <div className="flex items-center gap-3">
                  <span className="rounded-xl bg-indigo-50 p-2.5 text-indigo-600">
                    <FileText size={19} />
                  </span>
                  <div>
                    <h2 className="font-semibold text-[#101d43]">
                      Task information
                    </h2>
                    <p className="text-xs text-slate-500">
                      What needs to be done
                    </p>
                  </div>
                </div>
                <div className="mt-5 grid gap-4 sm:grid-cols-2">
                  <Info label="Task type" value={label(assignment.task_type)} />
                  <Info
                    label="Current status"
                    value={label(assignment.status)}
                  />
                  <Info label="Created" value={date(assignment.created_at)} />
                  <Info label="Accepted" value={date(assignment.accepted_at)} />
                  <Info
                    label="Completed"
                    value={date(assignment.completed_at)}
                  />
                </div>
                <div className="mt-5 border-t border-slate-100 pt-4">
                  <p className="text-[11px] font-bold tracking-wide text-slate-400">
                    INSTRUCTIONS
                  </p>
                  <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-slate-600">
                    {assignment.description ||
                      "No additional instructions were provided."}
                  </p>
                </div>
              </article>

              <article className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6">
                <div className="flex items-center gap-3">
                  <span className="rounded-xl bg-emerald-50 p-2.5 text-emerald-600">
                    <Clock3 size={19} />
                  </span>
                  <div>
                    <h2 className="font-semibold text-[#101d43]">Activity</h2>
                    <p className="text-xs text-slate-500">
                      Updates on this assignment
                    </p>
                  </div>
                  {assignment.assigned_to !== null && (
                    <button
                      type="button"
                      onClick={() => {
                        setShowUpdateForm((show) => !show);
                        setUpdateError("");
                      }}
                      className="ml-auto inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-2 text-xs font-semibold text-white transition hover:bg-indigo-700"
                    >
                      <Plus size={14} /> Add update
                    </button>
                  )}
                </div>
                {showUpdateForm && (
                  <form onSubmit={(event) => void addUpdate(event)} className="mt-5 space-y-3 rounded-xl bg-slate-50 p-4">
                    <label className="block text-xs font-semibold text-slate-600">
                      Update type
                      <select
                        value={newUpdateType}
                        onChange={(event) => setNewUpdateType(event.target.value as UpdateType)}
                        className="mt-1.5 block w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700"
                      >
                        <option value="progress">Progress</option>
                        <option value="note">Note</option>
                        <option value="issue">Issue</option>
                        <option value="location">Location</option>
                      </select>
                    </label>
                    <label className="block text-xs font-semibold text-slate-600">
                      Description
                      <textarea
                        value={newUpdateDescription}
                        onChange={(event) => setNewUpdateDescription(event.target.value)}
                        maxLength={2000}
                        required
                        rows={3}
                        placeholder="Share a brief update about this assignment"
                        className="mt-1.5 block w-full resize-y rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm font-normal text-slate-700 outline-none focus:border-indigo-400"
                      />
                    </label>
                    {updateError && <p role="alert" className="text-sm text-red-700">{updateError}</p>}
                    <div className="flex justify-end gap-2">
                      <button type="button" onClick={() => setShowUpdateForm(false)} className="rounded-lg px-3 py-2 text-xs font-semibold text-slate-600">Cancel</button>
                      <button type="submit" disabled={savingUpdate || !newUpdateDescription.trim()} className="rounded-lg bg-indigo-600 px-3 py-2 text-xs font-semibold text-white disabled:opacity-50">
                        {savingUpdate ? "Adding…" : "Post update"}
                      </button>
                    </div>
                  </form>
                )}
                {updates.length ? (
                  <div className="mt-5 space-y-4">
                    {updates.map((update) => (
                      <div
                        key={update.id}
                        className="flex gap-3 border-l-2 border-indigo-100 pl-4"
                      >
                        <span className="mt-1 rounded-full bg-indigo-50 p-1.5 text-indigo-600">
                          <CheckCircle2 size={14} />
                        </span>
                        <div className="min-w-0">
                          <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
                            <p className="text-sm font-semibold text-[#101d43]">
                              {label(update.update_type)}
                            </p>
                            <time className="text-xs text-slate-400">
                              {date(update.created_at)}
                            </time>
                          </div>
                          <p className="mt-1 whitespace-pre-wrap text-sm leading-5 text-slate-600">
                            {update.description}
                          </p>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="mt-5 rounded-xl bg-slate-50 px-4 py-6 text-center text-sm text-slate-500">
                    No activity updates have been added yet.
                  </div>
                )}
                <div className="mt-5 flex items-center justify-between border-t border-slate-100 pt-4">
                  <span className="text-xs text-slate-500">
                    {updates.length ? `Page ${updatesPage + 1}` : "No updates"}
                  </span>
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() => setUpdatesPage((page) => Math.max(0, page - 1))}
                      disabled={updatesPage === 0 || loading}
                      className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-600 disabled:cursor-not-allowed disabled:opacity-40"
                    ><ChevronLeft size={14} /> Previous</button>
                    <button
                      type="button"
                      onClick={() => setUpdatesPage((page) => page + 1)}
                      disabled={!hasNextUpdatesPage || loading}
                      className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-600 disabled:cursor-not-allowed disabled:opacity-40"
                    >Next <ChevronRight size={14} /></button>
                  </div>
                </div>
              </article>
            </section>

            <aside className="space-y-4">
              <article className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6">
                <div className="flex items-center gap-3">
                  <span className="rounded-xl bg-rose-50 p-2.5 text-rose-500">
                    <PawPrint size={19} />
                  </span>
                  <div>
                    <h2 className="font-semibold text-[#101d43]">
                      Related report
                    </h2>
                    <p className="text-xs text-slate-500">
                      Report #{assignment.report.id}
                    </p>
                  </div>
                </div>
                <div className="mt-5 space-y-4">
                  <Info
                    label="Report type"
                    value={label(assignment.report.report_type)}
                  />
                  {assignment.report.dog && (
                    <Info
                      label="Dog"
                      value={`${assignment.report.dog.dog_code}${assignment.report.dog.color ? ` · ${assignment.report.dog.color}` : ""}`}
                    />
                  )}
                  <div className="rounded-xl bg-slate-50 p-4">
                    <div className="flex items-start gap-2 text-slate-500">
                      <MapPin
                        size={16}
                        className="mt-0.5 shrink-0 text-indigo-500"
                      />
                      <div>
                        <p className="text-sm font-semibold text-[#101d43]">
                          {assignment.report.landmark}
                        </p>
                        <p className="mt-1 text-xs">
                          {assignment.report.area_name},{" "}
                          {assignment.report.district},{" "}
                          {assignment.report.state} · PIN{" "}
                          {assignment.report.pincode}
                        </p>
                      </div>
                    </div>
                  </div>
                  <div>
                    <p className="text-[11px] font-bold tracking-wide text-slate-400">
                      REPORT DESCRIPTION
                    </p>
                    <p className="mt-2 text-sm leading-6 text-slate-600">
                      {assignment.report.description ||
                        "No report description was provided."}
                    </p>
                  </div>
                </div>
              </article>
              <div className="rounded-2xl border border-indigo-100 bg-indigo-50/70 p-5">
                <div className="flex items-center gap-2 text-indigo-600">
                  <CalendarDays size={17} />
                  <h2 className="text-sm font-semibold">
                    Keep your progress updated
                  </h2>
                </div>
                <p className="mt-2 text-sm leading-5 text-slate-600">
                  Assignment status and field updates help your community
                  coordinate care.
                </p>
              </div>
            </aside>
          </div>
        </>
      )}
    </div>
  );
}

function Info({ label: title, value }: { label: string; value: string }) {
  return (
    <div className="min-w-0">
      <p className="text-[11px] font-bold tracking-wide text-slate-400">
        {title.toUpperCase()}
      </p>
      <p className="mt-1 break-words text-sm font-medium text-slate-700">
        {value}
      </p>
    </div>
  );
}
