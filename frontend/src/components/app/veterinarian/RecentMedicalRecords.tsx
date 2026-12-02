import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { FileText, ArrowRight } from "lucide-react";
import api from "../../../lib/api";

interface RecordItem { id: number; diagnosis: string | null; examined_at: string; dog?: { dog_code: string; area_name: string; name?: string } | null; }

export default function RecentMedicalRecords() {
  const [rows, setRows] = useState<RecordItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  useEffect(() => { let active = true; api.get<RecordItem[]>("/veterinary-records/", { params: { scope: "personal", limit: 5, offset: 0, sort_by: "examined_at", order: "desc" } }).then(({data}) => { if(active) setRows(data); }).catch(() => { if(active) setError(true); }).finally(() => { if(active) setLoading(false); }); return () => { active = false; }; }, []);
  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5">
      <div className="mb-5 flex items-center justify-between"><div><h2 className="text-base font-bold text-slate-900">Recent medical records</h2><p className="mt-1 text-sm text-slate-500">Latest examinations and treatment records.</p></div><Link to="/veterinarian/medical-care" className="flex items-center gap-1 text-sm font-semibold text-indigo-600 hover:text-indigo-700">View all <ArrowRight size={16} /></Link></div>
      {loading ? <p role="status" className="py-6 text-center text-sm text-slate-500">Loading recent records…</p> : error ? <p role="alert" className="rounded-xl bg-red-50 p-4 text-sm text-red-700">Recent records could not be loaded.</p> : rows.length === 0 ? <div className="flex items-center gap-3 rounded-xl bg-slate-50 p-4"><FileText size={20} className="text-indigo-600"/><p className="text-sm text-slate-500">No records have been created yet.</p></div> : <div className="space-y-3">{rows.map(row => <div key={row.id} className="flex items-center gap-3 rounded-xl bg-slate-50 p-3"><div className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-indigo-50 text-indigo-600"><FileText size={18}/></div><div className="min-w-0 flex-1"><p className="truncate text-sm font-semibold text-slate-800">{row.dog?.dog_code || "Patient"} · {row.diagnosis || "Examination"}</p><p className="text-xs text-slate-500">{new Date(row.examined_at).toLocaleDateString()}</p></div></div>)}</div>}
    </section>
  );
}
