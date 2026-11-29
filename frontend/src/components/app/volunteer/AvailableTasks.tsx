import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  MapPin,
  Clock,
  ArrowRight,
  HeartPulse,
  Truck,
  Syringe,
  Utensils,
  ClipboardList,
} from "lucide-react";
import api from "../../../lib/api";

type Task = {
  id: number;
  title: string;
  task_type: string;
  priority: "low" | "normal" | "high" | "urgent";
  created_at: string;
  report_id: number;
};

type VolunteerProfile = {
  service_pincodes?: string[] | null;
  pincode?: string | null;
  approval_status?: "pending" | "approved" | "rejected";
};

const taskIcons: Record<string, typeof HeartPulse> = {
  rescue: HeartPulse,
  transport: Truck,
  vaccination: Syringe,
  feeding: Utensils,
};

const taskLabels: Record<string, string> = {
  medical_care: "Medical care",
  sterilization: "Sterilization",
};

const priorityStyles = {
  low: "bg-slate-100 text-slate-600",
  normal: "bg-blue-50 text-blue-600",
  high: "bg-amber-50 text-amber-700",
  urgent: "bg-rose-50 text-rose-600",
};

export default function AvailableTasks() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<"pending" | "rejected" | "forbidden" | "general" | null>(null);
  const [noServiceArea, setNoServiceArea] = useState(false);

  useEffect(() => {
    let active = true;

    async function fetchTasks() {
      setLoading(true);
      setError(null);
      setNoServiceArea(false);
      try {
        const { data: profile } = await api.get<VolunteerProfile>("/volunteers/me");
        if (profile.approval_status && profile.approval_status !== "approved") {
          if (active) {
            setTasks([]);
            setError(profile.approval_status);
          }
          return;
        }
        const pincodes = [...new Set(
          (profile.service_pincodes?.length
            ? profile.service_pincodes
            : profile.pincode
              ? [profile.pincode]
              : []
          ).filter((pincode): pincode is string => Boolean(pincode?.trim())),
        )];

        if (pincodes.length === 0) {
          if (active) {
            setTasks([]);
            setNoServiceArea(true);
          }
          return;
        }

        const responses = await Promise.all(
          pincodes.map((pincode) =>
            api.get<Task[]>("/assignments/available", {
              params: { pincode, limit: 3 },
            }),
          ),
        );
        const newestTasks = new Map<number, Task>();
        responses.forEach(({ data }) => {
          data.forEach((task) => newestTasks.set(task.id, task));
        });

        const recent = [...newestTasks.values()]
          .sort(
            (a, b) =>
              new Date(b.created_at).getTime() - new Date(a.created_at).getTime(),
          )
          .slice(0, 3);
        if (active) setTasks(recent);
      } catch (fetchError) {
        console.error("Failed to fetch available tasks", fetchError);
        if (active) {
          const status = (fetchError as { response?: { status?: number } })?.response?.status;
          setError(status === 403 ? "forbidden" : "general");
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    void fetchTasks();
    return () => {
      active = false;
    };
  }, []);

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5">
      <div className="mb-5 flex items-center justify-between">
        <div>
          <h2 className="text-base font-bold text-slate-900">Available tasks</h2>
          <p className="mt-1 text-sm text-slate-500">
            Recent open assignments in your service areas.
          </p>
        </div>

        <Link
          to="/volunteer/tasks"
          className="flex items-center gap-1 text-sm font-semibold text-indigo-600 hover:text-indigo-700"
        >
          View all <ArrowRight size={16} />
        </Link>
      </div>

      {loading ? (
        <p className="py-6 text-center text-sm text-slate-500">Loading available tasks…</p>
      ) : error ? (
        <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-5 text-center">
          <p className="text-sm font-semibold text-amber-900">
            {error === "pending"
              ? "Your volunteer application is awaiting approval"
              : error === "rejected"
                ? "Your volunteer application wasn’t approved"
                : error === "forbidden"
                  ? "You don’t have access to available tasks"
                  : "We couldn’t load available tasks"}
          </p>
          <p className="mx-auto mt-1 max-w-md text-sm text-amber-800">
            {error === "pending"
              ? "The assignments endpoint requires an approved volunteer profile. An administrator needs to approve your application before these tasks are available."
              : error === "rejected"
                ? "The assignments endpoint requires an approved volunteer profile. Contact your administrator if you think this status is incorrect."
                : error === "forbidden"
                  ? "Your account isn’t authorized to view these assignments. Confirm you’re signed in with an approved volunteer account."
                  : "Please try again in a moment. If this keeps happening, check your connection or contact support."}
          </p>
        </div>
      ) : tasks.length === 0 ? (
        <div className="rounded-xl bg-slate-50 px-4 py-7 text-center">
          <ClipboardList size={28} className="mx-auto mb-2 text-slate-300" />
          <p className="text-sm font-semibold text-slate-700">
            {noServiceArea ? "Add service pincodes to see nearby tasks" : "No tasks in your service areas yet"}
          </p>
          <p className="mx-auto mt-1 max-w-md text-sm text-slate-500">
            {noServiceArea
              ? "Update your volunteer profile with the pincodes you serve. We’ll show open assignments for those areas here."
              : "There are no open assignments matching your service pincodes right now. Check back soon or browse all tasks."}
          </p>
          {noServiceArea && (
            <Link to="/volunteer/profile" className="mt-4 inline-flex rounded-lg bg-white px-4 py-2 text-sm font-semibold text-indigo-600 shadow-sm ring-1 ring-slate-200 hover:bg-slate-50">
              Update service areas
            </Link>
          )}
        </div>
      ) : (
        <div className="space-y-4">
          {tasks.map((task) => {
            const Icon = taskIcons[task.task_type] ?? HeartPulse;
            const priority = priorityStyles[task.priority] ?? priorityStyles.normal;
            return (
              <div
                key={task.id}
                className="flex gap-3 border-b border-slate-100 pb-4 last:border-0 last:pb-0"
              >
                <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
                  <Icon size={20} />
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="text-sm font-semibold text-slate-900">{task.title}</h3>
                    <span className={`rounded-full px-2.5 py-1 text-xs font-medium capitalize ${priority}`}>
                      {task.priority}
                    </span>
                  </div>
                  <p className="mt-1 text-sm text-slate-500">
                    {taskLabels[task.task_type] ?? task.task_type.replaceAll("_", " ")}
                  </p>
                  <div className="mt-2 flex items-center gap-1 text-xs text-slate-400">
                    <MapPin size={13} />
                    Service area
                    <span className="mx-1">·</span>
                    <Clock size={13} />
                    {new Date(task.created_at).toLocaleDateString()}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
}
