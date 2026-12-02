import { Link } from "react-router-dom";
import { Syringe, Pill, CalendarDays, ArrowRight } from "lucide-react";
import type { MedicalAssignment } from "../../../pages/veterinarian/OverviewPage";
import { formatAssignmentDate } from "../../../pages/veterinarian/OverviewPage";

export default function UpcomingCare({ assignments }: { assignments: MedicalAssignment[] }) {
  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5">
      <div className="mb-5 flex items-center justify-between"><div><h2 className="text-base font-bold text-slate-900">Upcoming care</h2><p className="mt-1 text-sm text-slate-500">Active assignments requiring follow-up.</p></div><Link to="/veterinarian/medical-care" className="flex items-center gap-1 text-sm font-semibold text-indigo-600 hover:text-indigo-700">View all <ArrowRight size={16} /></Link></div>
      <div className="space-y-4">
        {assignments.map((item) => { const Icon = item.title.toLowerCase().includes("vaccin") ? Syringe : Pill; return <div key={item.id} className="flex gap-3 border-b border-slate-100 pb-4 last:border-0 last:pb-0"><div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600"><Icon size={20} /></div><div className="min-w-0 flex-1"><div className="flex flex-wrap items-center gap-2"><h3 className="text-sm font-semibold text-slate-900">{item.title}</h3><span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium capitalize text-slate-700">{item.status.replaceAll("_", " ")}</span></div><p className="mt-1 text-xs font-medium text-slate-500">{item.dog_id ? `Dog #${item.dog_id}` : item.provisional_dog?.area_name || "Provisional dog"}</p><div className="mt-2 flex flex-wrap items-center gap-3 text-xs text-slate-400"><span className="flex items-center gap-1"><CalendarDays size={13} />Updated {formatAssignmentDate(item.claimed_at || item.created_at)}</span>{item.provisional_dog?.pincode && <span>{item.provisional_dog.pincode}</span>}</div></div></div>; })}
        {assignments.length === 0 && <p className="py-6 text-center text-sm text-slate-400">No active care assignments.</p>}
      </div>
    </section>
  );
}
