import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, ClipboardList, Clock, CheckCircle2, PlayCircle, UserRound } from "lucide-react";
import { useAuth } from "../../hooks/useAuth";
import { PageHeader, StatCard, StatusBadge } from "../../components/app/shared/Shared";
import api from "../../lib/api";

interface AdminStatistics {
  total_dogs: number;
  pending_reports: number;
  approved_volunteers: number;
  pending_applications: number;
  available_assignments: number;
  accepted_assignments: number;
  in_progress_assignments: number;
  completed_assignments: number;
  recent_applications: VolunteerApplication[];
  recent_reports: AdminReport[];
}

interface VolunteerApplication {
  id: number;
  username: string;
  email: string;
  state: string;
  district: string;
  area_name: string;
  created_at: string;
}

interface AdminReport {
  id: number;
  report_type: string;
  description?: string | null;
  state: string;
  district: string;
  area_name: string;
  status: string;
  created_at: string;
}

const emptyStatistics: AdminStatistics = {
  total_dogs: 0, pending_reports: 0, approved_volunteers: 0, pending_applications: 0,
  available_assignments: 0, accepted_assignments: 0, in_progress_assignments: 0, completed_assignments: 0,
  recent_applications: [], recent_reports: [],
};

const formatDate = (value: string) => new Date(value).toLocaleDateString(undefined, { dateStyle: "medium" });

export default function OverviewPage() {
  const { user } = useAuth();
  const [statistics, setStatistics] = useState(emptyStatistics);
  const [error, setError] = useState(false);

  useEffect(() => {
    if (!user) return;
    let active = true;
    api.get<AdminStatistics>("/admin/statistics").then(({ data }) => {
      if (!active) return;
      setStatistics(data);
    }).catch((fetchError) => {
      console.error("Failed to fetch admin dashboard", fetchError);
      if (active) setError(true);
    });
    return () => { active = false; };
  }, [user]);

  if (!user) return null;

  const assignments = [
    { label: "Available", value: statistics.available_assignments, color: "bg-indigo-500", icon: ClipboardList },
    { label: "Accepted", value: statistics.accepted_assignments, color: "bg-sky-500", icon: Clock },
    { label: "In progress", value: statistics.in_progress_assignments, color: "bg-amber-500", icon: PlayCircle },
    { label: "Completed", value: statistics.completed_assignments, color: "bg-emerald-500", icon: CheckCircle2 },
  ];
  const totalAssignments = assignments.reduce((sum, item) => sum + item.value, 0);

  return <>
    <PageHeader eyebrow="ADMINISTRATION" title={`Welcome back, ${user.username}`} description="Here's what's happening across Dog Territory today." />
    {error && <p className="mb-4 rounded-lg bg-rose-50 p-3 text-sm text-rose-700" role="alert">Some dashboard details could not be loaded. Refresh the page to try again.</p>}
    <div className="stats-grid">
      <StatCard label="Total dogs" value={String(statistics.total_dogs)} icon="🐕" footnote="Registered on the platform" />
      <StatCard label="Pending reports" value={String(statistics.pending_reports)} icon="📋" footnote="Require your attention" />
      <StatCard label="Approved volunteers" value={String(statistics.approved_volunteers)} icon="🤝" footnote="Active on the platform" />
      <StatCard label="Pending applications" value={String(statistics.pending_applications)} icon="👤" footnote="Awaiting verification" />
    </div>

    <div className="mt-6 grid grid-cols-1 gap-6 xl:grid-cols-2">
      <section className="rounded-2xl border border-slate-200 bg-white p-5">
        <div className="mb-5 flex items-center justify-between"><div><h2 className="text-base font-bold text-slate-900">Pending volunteer applications</h2><p className="mt-1 text-sm text-slate-500">Latest volunteer signups awaiting review.</p></div><Link to="/admin/volunteers" className="flex items-center gap-1 text-sm font-semibold text-indigo-600">View all <ArrowRight size={16} /></Link></div>
        <div className="space-y-4">{statistics.recent_applications.map((application) => <div key={application.id} className="flex items-center gap-3 border-b border-slate-100 pb-4 last:border-0 last:pb-0"><div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-indigo-50 text-indigo-600"><UserRound size={20} /></div><div className="min-w-0 flex-1"><h3 className="truncate text-sm font-semibold text-slate-900">{application.username}</h3><p className="truncate text-xs text-slate-500">{application.email}</p><p className="mt-1 text-xs text-slate-400">{[application.area_name, application.district, application.state].filter(Boolean).join(", ")} · {formatDate(application.created_at)}</p></div><span className="rounded-full bg-amber-50 px-3 py-1 text-xs font-medium text-amber-700">Pending</span></div>)}{statistics.recent_applications.length === 0 && <p className="py-8 text-center text-sm text-slate-400">No pending volunteer applications.</p>}</div>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-5">
        <div className="mb-5 flex items-center justify-between"><div><h2 className="text-base font-bold text-slate-900">Recent reports</h2><p className="mt-1 text-sm text-slate-500">Latest reports from the community.</p></div><Link to="/admin/reports" className="flex items-center gap-1 text-sm font-semibold text-indigo-600">View all <ArrowRight size={16} /></Link></div>
        <div className="space-y-4">{statistics.recent_reports.map((report) => <Link to={`/admin/reports/${report.id}`} key={report.id} className="flex items-center gap-3 border-b border-slate-100 pb-4 last:border-0 last:pb-0"><div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-rose-50 text-xl">🐕</div><div className="min-w-0 flex-1"><h3 className="truncate text-sm font-semibold capitalize text-slate-900">{report.report_type.replaceAll("_", " ")}</h3><p className="mt-1 line-clamp-1 text-xs text-slate-500">{report.description || "No description provided"}</p><p className="mt-1 text-xs text-slate-400">{[report.area_name, report.district, report.state].filter(Boolean).join(", ")} · {formatDate(report.created_at)}</p></div><StatusBadge status={report.status} /></Link>)}{statistics.recent_reports.length === 0 && <p className="py-8 text-center text-sm text-slate-400">No reports found.</p>}</div>
      </section>
    </div>

    <div className="mt-6">
      <section className="rounded-2xl border border-slate-200 bg-white p-5">
        <div className="mb-5"><h2 className="text-base font-bold text-slate-900">Assignment overview</h2><p className="mt-1 text-sm text-slate-500">Track community care work across the platform.</p></div>
        <div className="mb-6 grid grid-cols-2 gap-3 lg:grid-cols-4">{assignments.map(({ label, value, icon: Icon }) => <div key={label} className="rounded-xl bg-slate-50 p-3"><div className="mb-2 flex items-center justify-between"><Icon size={17} className="text-slate-500" /><span className="text-xl font-bold text-slate-900">{value}</span></div><p className="text-xs font-medium text-slate-500">{label}</p></div>)}</div>
        <div className="mb-2 flex items-center justify-between"><span className="text-sm font-semibold text-slate-700">Assignment distribution</span><span className="text-xs text-slate-400">{totalAssignments} total</span></div>
        <div className="flex h-3 w-full overflow-hidden rounded-full bg-slate-100">{assignments.map((item) => <div key={item.label} className={`${item.color} transition-all`} style={{ width: `${totalAssignments ? (item.value / totalAssignments) * 100 : 0}%` }} />)}</div>
        <div className="mt-3 flex flex-wrap gap-x-4 gap-y-2">{assignments.map((item) => <div key={item.label} className="flex items-center gap-1.5"><span className={`h-2 w-2 rounded-full ${item.color}`} /><span className="text-xs text-slate-500">{item.label}</span></div>)}</div>
      </section>
    </div>
  </>;
}
