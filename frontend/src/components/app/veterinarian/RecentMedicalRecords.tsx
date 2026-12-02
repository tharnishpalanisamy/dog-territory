import { Link } from "react-router-dom";
import { FileText, ArrowRight } from "lucide-react";

export default function RecentMedicalRecords() {
  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5">
      <div className="mb-5 flex items-center justify-between"><div><h2 className="text-base font-bold text-slate-900">Recent medical records</h2><p className="mt-1 text-sm text-slate-500">Latest examinations and treatment records.</p></div><Link to="/veterinarian/medical-care" className="flex items-center gap-1 text-sm font-semibold text-indigo-600 hover:text-indigo-700">View all <ArrowRight size={16} /></Link></div>
      <div className="flex items-center gap-3 rounded-xl bg-slate-50 p-4"><div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600"><FileText size={20} /></div><p className="text-sm text-slate-500">Medical records will appear here when a records listing endpoint is available.</p></div>
    </section>
  );
}
