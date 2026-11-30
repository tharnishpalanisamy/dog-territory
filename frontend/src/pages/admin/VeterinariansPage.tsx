import { useCallback, useEffect, useState } from "react";
import { Award, Check, Clock, Loader2, Mail, MapPin, Phone, RefreshCw, Stethoscope, Users, X } from "lucide-react";
import api from "../../lib/api";

type Veterinarian = {
  id: number;
  user_id: number;
  username?: string | null;
  email?: string | null;
  clinic_id: number;
  full_name: string;
  phone: string;
  qualification: string;
  license_number: string;
  specialization: string | null;
  years_of_experience: number | null;
  license_document_path?: string | null;
  approval_status: "pending" | "approved" | "rejected" | "suspended";
};

export default function AdminVeterinariansPage() {
  const [rows, setRows] = useState<Veterinarian[]>([]);
  const [tab, setTab] = useState<"active" | "pending">("active");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selected, setSelected] = useState<Veterinarian | null>(null);

  const load = useCallback(async () => {
    setLoading(true); setError("");
    try {
      const [active, pending] = await Promise.all([
        api.get<Veterinarian[]>("/veterinarians/", { params: { approval_status: "approved", page: 1, limit: 100 } }),
        api.get<Veterinarian[]>("/veterinarians/pending", { params: { page: 1, limit: 100 } }),
      ]);
      setRows([...active.data, ...pending.data]);
    } catch { setError("Could not load veterinarians. Please try again."); }
    finally { setLoading(false); }
  }, []);

  useEffect(() => { void load(); }, [load]);

  async function review(vet: Veterinarian, status: "approved" | "rejected") {
    try {
      await api.patch(`/veterinarians/${vet.id}/approval`, { approval_status: status, rejection_reason: status === "rejected" ? "Application declined by administrator" : null });
      await load();
    } catch { setError("Could not update this veterinarian request."); }
  }

  const visible = rows.filter((row) => row.approval_status === (tab === "active" ? "approved" : "pending"));
  const fields: [string, string][] = selected ? [
    ["Email", selected.email || "Not provided"], ["Phone", selected.phone],
    ["License number", selected.license_number], ["Qualification", selected.qualification],
    ["Specialization", selected.specialization || "Not specified"],
    ["Experience", selected.years_of_experience == null ? "Not provided" : `${selected.years_of_experience} years`],
    ["Clinic ID", String(selected.clinic_id)], ["Application ID", String(selected.id)],
  ] : [];
  const icons = [Mail, Phone, Award, Stethoscope, Stethoscope, Clock, MapPin, Users];

  return <section className="space-y-6">
    <header className="flex flex-wrap items-end justify-between gap-4"><div><p className="text-sm font-semibold uppercase tracking-wider text-indigo-600">Veterinary network</p><h1 className="mt-1 text-3xl font-bold text-slate-900">Veterinarians</h1><p className="mt-2 text-sm text-slate-500">Manage active veterinarians and review new requests.</p></div><button onClick={() => void load()} className="inline-flex items-center gap-2 rounded-xl border bg-white px-4 py-2.5 text-sm font-semibold"><RefreshCw size={16}/> Refresh</button></header>
    <div className="flex gap-2 border-b border-slate-200">{(["active", "pending"] as const).map((value) => <button key={value} onClick={() => setTab(value)} className={`px-4 py-3 text-sm font-semibold capitalize ${tab === value ? "border-b-2 border-indigo-600 text-indigo-700" : "text-slate-500"}`}>{value} veterinarians <span className="ml-1 rounded-full bg-slate-100 px-2 py-0.5">{rows.filter((row) => row.approval_status === (value === "active" ? "approved" : "pending")).length}</span></button>)}</div>
    {error && <p role="alert" className="rounded-xl bg-red-50 p-4 text-sm text-red-700">{error}</p>}
    {loading ? <div className="flex justify-center py-16"><Loader2 className="animate-spin text-indigo-600"/></div> : visible.length === 0 ? <div className="rounded-2xl border border-dashed bg-white py-16 text-center text-slate-500"><Stethoscope className="mx-auto mb-3"/><p>No {tab} veterinarians found.</p></div> : <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">{visible.map((vet) => <article key={vet.id} onClick={() => setSelected(vet)} onKeyDown={(event) => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); setSelected(vet); } }} role="button" tabIndex={0} className="cursor-pointer rounded-2xl border bg-white p-5 shadow-sm hover:border-indigo-300 hover:shadow-md"><div className="flex items-start justify-between gap-3"><div><h2 className="font-bold text-slate-900">Dr. {vet.full_name}</h2><p className="mt-1 text-sm text-indigo-700">{vet.qualification}</p></div><span className={`rounded-full px-3 py-1 text-xs font-semibold ${tab === "active" ? "bg-emerald-50 text-emerald-700" : "bg-amber-50 text-amber-700"}`}>{tab === "active" ? "Active" : "Pending"}</span></div><div className="mt-4 space-y-1 text-sm text-slate-600"><p>{vet.specialization || "General veterinary care"}</p><p>{vet.phone} · Clinic #{vet.clinic_id}</p><p>License: {vet.license_number}</p><p>{vet.years_of_experience ?? "Experience not listed"} years experience</p></div><p className="mt-3 text-xs font-semibold text-indigo-600">View full details</p></article>)}</div>}
    {selected && <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/50 p-4" onMouseDown={(event) => { if (event.target === event.currentTarget) setSelected(null); }}><section role="dialog" aria-modal="true" aria-labelledby="veterinarian-application-title" className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-2xl bg-white p-6 shadow-2xl"><div className="flex items-start justify-between"><div><p className="text-sm font-semibold uppercase tracking-wider text-indigo-600">{tab === "pending" ? "Pending application" : "Active veterinarian"}</p><h2 id="veterinarian-application-title" className="mt-1 text-2xl font-bold text-slate-900">Dr. {selected.full_name}</h2></div><button aria-label="Close" onClick={() => setSelected(null)} className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"><X/></button></div><dl className="mt-6 grid gap-4 sm:grid-cols-2">{fields.map(([label, value], index) => { const Icon = icons[index]; return <div key={label} className="rounded-xl bg-slate-50 p-4"><dt className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-500"><Icon size={15}/>{label}</dt><dd className="mt-2 break-words text-sm font-medium text-slate-900">{value}</dd></div>; })}</dl>{selected.license_document_path && <p className="mt-4 rounded-xl bg-slate-50 p-4 text-sm text-slate-600">License document uploaded for review.</p>}<div className="mt-6 flex justify-end gap-2"><button onClick={() => setSelected(null)} className="rounded-lg border px-4 py-2 text-sm font-semibold">Close</button>{tab === "pending" && <><button onClick={() => { void review(selected, "rejected"); setSelected(null); }} className="inline-flex items-center gap-1 rounded-lg bg-red-50 px-3 py-2 text-sm font-semibold text-red-700"><X size={15}/> Reject</button><button onClick={() => { void review(selected, "approved"); setSelected(null); }} className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-3 py-2 text-sm font-semibold text-white"><Check size={15}/> Approve</button></>}</div></section></div>}
  </section>;
}
