import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  CalendarDays,
  ClipboardList,
  RefreshCw,
} from "lucide-react";
import api from "../../../lib/api";

type Assignment = {
  id: number;
  title: string;
  task_type: string;
  status: "accepted" | "in_progress";
  created_at: string;
};

const statusStyles = {
  accepted: "bg-blue-50 text-blue-700",
  in_progress: "bg-amber-50 text-amber-700",
};

export default function MyAssignments() {
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [loading, setLoading] = useState(true);
  const [hasError, setHasError] = useState(false);

  const fetchAssignments = useCallback(async (isActive: () => boolean = () => true) => {
    setLoading(true);
    setHasError(false);

    try {
      // The API accepts one status per request. Fetch both active statuses,
      // then show the two most recently created assignments together.
      const responses = await Promise.all(
        (["accepted", "in_progress"] as const).map((status) =>
          api.get<Assignment[]>("/assignments/assigned", {
            params: {
              status,
              sort_by: "created_at",
              sort_order: "desc",
              page: 1,
              page_size: 10,
            },
          }),
        ),
      );

      if (!isActive()) return;
      const newest = responses
        .flatMap(({ data }) => data)
        .sort(
          (a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime(),
        );
      setAssignments(newest.slice(0, 2));
    } catch (error) {
      console.error("Failed to fetch active assignments", error);
      if (isActive()) setHasError(true);
    } finally {
      if (isActive()) setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;
    void fetchAssignments(() => active);
    return () => {
      active = false;
    };
  }, [fetchAssignments]);

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5">
      <div className="mb-5 flex items-center justify-between">
        <div>
          <h2 className="text-base font-bold text-slate-900">
            My active assignments
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            Tasks you've accepted and are working on.
          </p>
        </div>

        <Link
          to="/volunteer/assignments"
          className="flex items-center gap-1 text-sm font-semibold text-indigo-600 hover:text-indigo-700"
        >
          View all <ArrowRight size={16} />
        </Link>
      </div>

      {loading ? (
        <p className="py-8 text-center text-sm text-slate-500">
          Loading active assignments…
        </p>
      ) : hasError ? (
        <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-6 text-center">
          <p className="text-sm font-semibold text-rose-900">
            Your assignments couldn't be loaded
          </p>
          <p className="mt-1 text-sm text-rose-700">
            Check your connection and try again. If this continues, sign in again.
          </p>
          <button
            type="button"
            onClick={() => void fetchAssignments()}
            className="mt-4 inline-flex items-center gap-2 rounded-lg bg-white px-3 py-2 text-sm font-semibold text-rose-700 shadow-sm ring-1 ring-rose-200 hover:bg-rose-100"
          >
            <RefreshCw size={15} /> Try again
          </button>
        </div>
      ) : assignments.length === 0 ? (
        <div className="py-8 text-center">
          <ClipboardList size={28} className="mx-auto mb-2 text-slate-300" />
          <p className="text-sm font-medium text-slate-600">
            You're all caught up
          </p>
          <p className="mx-auto mt-1 max-w-sm text-sm text-slate-500">
            Accepted and in progress assignments will appear here. Browse open tasks when you're ready for your next one.
          </p>
          <Link
            to="/volunteer/tasks"
            className="mt-4 inline-flex items-center gap-1 text-sm font-semibold text-indigo-600 hover:text-indigo-700"
          >
            Browse available tasks <ArrowRight size={15} />
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {assignments.map((assignment) => (
            <div
              key={assignment.id}
              className="flex gap-3 border-b border-slate-100 pb-4 last:border-0 last:pb-0"
            >
              <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
                <ClipboardList size={20} />
              </div>

              <div className="min-w-0 flex-1">
                <div className="flex flex-wrap items-center gap-2">
                  <h3 className="text-sm font-semibold text-slate-900">
                    {assignment.title}
                  </h3>
                  <span
                    className={`rounded-full px-2.5 py-1 text-xs font-medium ${statusStyles[assignment.status]}`}
                  >
                    {assignment.status === "in_progress" ? "In progress" : "Accepted"}
                  </span>
                </div>

                <p className="mt-1 text-sm capitalize text-slate-500">
                  {assignment.task_type.replaceAll("_", " ")}
                </p>

                <div className="mt-2 flex flex-wrap items-center gap-3 text-xs text-slate-400">
                  <span className="flex items-center gap-1">
                    <CalendarDays size={13} />
                    {new Date(assignment.created_at).toLocaleDateString()}
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
