
import {
  Activity,
  MessageSquare,
  AlertCircle,
  MapPin,
} from "lucide-react";

export type AssignmentActivity = {
  id: number;
  updateType: "progress" | "note" | "issue" | "location";
  description: string;
  assignmentTitle: string;
  updatedBy: string;
  createdAt: string;
};

type Props = {
  activities: AssignmentActivity[];
  title?: string;
  subtitle?: string;
  loading?: boolean;
  error?: boolean;
  onRetry?: () => void;
};

const activityConfig = {
  progress: {
    label: "Progress update",
    icon: Activity,
    style: "bg-emerald-50 text-emerald-600",
  },
  note: {
    label: "Note added",
    icon: MessageSquare,
    style: "bg-indigo-50 text-indigo-600",
  },
  issue: {
    label: "Issue reported",
    icon: AlertCircle,
    style: "bg-rose-50 text-rose-600",
  },
  location: {
    label: "Location update",
    icon: MapPin,
    style: "bg-sky-50 text-sky-600",
  },
};

export default function RecentActivity({
  activities,
  title = "Recent activity",
  subtitle = "Latest updates from field assignments.",
  loading = false,
  error = false,
  onRetry,
}: Props) {

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5">
      <div className="mb-5">
        <h2 className="text-base font-bold text-slate-900">
            {title}
        </h2>
        <p className="mt-1 text-sm text-slate-500">
            {subtitle}
        </p>
    </div>

      {loading ? (
        <p className="py-8 text-center text-sm text-slate-500" role="status">
          Loading recent updates…
        </p>
      ) : error ? (
        <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-6 text-center" role="alert">
          <p className="text-sm font-semibold text-rose-900">
            Recent updates couldn't be loaded
          </p>
          <p className="mt-1 text-sm text-rose-700">
            Check your connection and try again.
          </p>
          {onRetry && (
            <button
              type="button"
              onClick={onRetry}
              className="mt-4 rounded-lg bg-white px-3 py-2 text-sm font-semibold text-rose-700 shadow-sm ring-1 ring-rose-200 hover:bg-rose-100"
            >
              Try again
            </button>
          )}
        </div>
      ) : activities.length === 0 ? (
        <div className="py-8 text-center">
          <Activity className="mx-auto mb-2 text-slate-300" size={28} />
          <p className="text-sm font-medium text-slate-600">
            No recent activity
          </p>
          <p className="mt-1 text-xs text-slate-400">
            Assignment updates will appear here.
          </p>
        </div>
      ) : (
        <div className="space-y-5">
          {activities.map((activity) => {
            const config = activityConfig[activity.updateType];
            const Icon = config.icon;

            return (
              <div key={activity.id} className="flex gap-3">
                <div
                  className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-xl ${config.style}`}
                >
                  <Icon size={18} />
                </div>

                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="text-sm font-semibold text-slate-900">
                      {config.label}
                    </span>

                    <span className="text-xs text-slate-400">
                      {activity.createdAt}
                    </span>
                  </div>

                  <p className="mt-1 text-sm text-slate-600">
                    {activity.description}
                  </p>

                  <p className="mt-1 text-xs text-slate-400">
                    {activity.updatedBy} · {activity.assignmentTitle}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
}
