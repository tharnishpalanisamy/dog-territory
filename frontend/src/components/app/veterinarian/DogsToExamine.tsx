import { Link } from "react-router-dom";
import { Dog, MapPin, ArrowRight, Stethoscope } from "lucide-react";
import type { MedicalAssignment } from "../../../pages/veterinarian/OverviewPage";

export default function DogsToExamine({ assignments }: { assignments: MedicalAssignment[] }) {
  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5">
      <div className="mb-5 flex items-center justify-between"><div><h2 className="text-base font-bold text-slate-900">Dogs requiring examination</h2><p className="mt-1 text-sm text-slate-500">Patients awaiting veterinary attention.</p></div><Link to="/veterinarian/medical-care" className="flex items-center gap-1 text-sm font-semibold text-indigo-600 hover:text-indigo-700">View all <ArrowRight size={16} /></Link></div>
      <div className="space-y-4">
        {assignments.map((item) => {
          const area = item.provisional_dog?.area_name;
          const location = [area, item.provisional_dog?.pincode].filter(Boolean).join(", ");
          return <div key={item.id} className="flex items-start gap-3 border-b border-slate-100 pb-4 last:border-0 last:pb-0"><div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600"><Dog size={21} /></div><div className="min-w-0 flex-1"><div className="flex flex-wrap items-center gap-2"><h3 className="text-sm font-semibold text-slate-900">{item.title}</h3><span className="rounded-full bg-amber-50 px-2.5 py-1 text-xs font-medium capitalize text-amber-700">{item.status.replaceAll("_", " ")}</span></div><p className="mt-1 text-sm text-slate-600">{item.provisional_dog?.medical_condition?.replaceAll("_", " ") || item.description}</p><div className="mt-2 flex flex-wrap items-center gap-3 text-xs text-slate-400">{location && <span className="flex items-center gap-1"><MapPin size={13} />{location}</span>}<span className="flex items-center gap-1"><Stethoscope size={13} />{item.dog_id ? `Dog #${item.dog_id}` : "Provisional dog"}</span></div></div></div>;
        })}
        {assignments.length === 0 && <p className="py-6 text-center text-sm text-slate-400">No dogs are awaiting examination.</p>}
      </div>
    </section>
  );
}
