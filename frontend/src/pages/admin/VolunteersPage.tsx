import { useCallback, useEffect, useState } from "react";
import { Check, Clock, Loader2, Mail, MapPin, Phone, RefreshCw, Users, X } from "lucide-react";
import api from "../../lib/api";

type Volunteer = {
  id: number;
  user_id: number;
  username?: string | null;
  email?: string | null;
  phone_number: string;
  state: string;
  district: string;
  area_name: string;
  pincode: string;
  availability: string;
  service_pincodes: string[];
  approval_status: "pending" | "approved" | "rejected";
};

export default function AdminVolunteersPage() {
  const [rows, setRows] = useState<Volunteer[]>([]);
  const [tab, setTab] = useState<"active" | "pending">("active");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selected, setSelected] = useState<Volunteer | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const response = await api.get<Volunteer[]>("/volunteers/", { params: { limit: 100, offset: 0 } });
      setRows(response.data);
    } catch {
      setError("Could not load volunteers. Please try again.");
    } finally { setLoading(false); }
  }, []);

  useEffect(() => { void load(); }, [load]);

  async function review(id: number, status: "approved" | "rejected") {
    try {
      await api.patch(`/volunteers/${id}/approval`, { approval_status: status });
      await load();
    } catch { setError("Could not update this volunteer request."); }
  }

  const visible = rows.filter((row) => row.approval_status === (tab === "active" ? "approved" : "pending"));
  const fields: [string, string][] = selected ? [
    ["Email", selected.email || "Not provided"], ["Phone", selected.phone_number],
    ["Application area", `${selected.area_name}, ${selected.district}, ${selected.state}`],
    ["Home pincode", selected.pincode], ["Availability", selected.availability],
    ["Service pincode", selected.pincode],
    ["Application ID", String(selected.id)],
  ] : [];
  const fieldIcons = [Mail, Phone, MapPin, MapPin, Clock, MapPin, Users];

  return <section className="space-y-6">
    <header className="flex flex-wrap items-end justify-between gap-4">
      <div><p className="text-sm font-semibold uppercase tracking-wider text-indigo-600">People who care</p><h1 className="mt-1 text-3xl font-bold text-slate-900">Volunteers</h1><p className="mt-2 text-sm text-slate-500">Manage active volunteers and review new requests.</p></div>
      <button onClick={() => void load()} className="inline-flex items-center gap-2 rounded-xl border bg-white px-4 py-2.5 text-sm font-semibold"><RefreshCw size={16}/> Refresh</button>
    </header>
    <div className="flex gap-2 border-b border-slate-200">{(["active", "pending"] as const).map((value) => <button key={value} onClick={() => setTab(value)} className={`px-4 py-3 text-sm font-semibold capitalize ${tab === value ? "border-b-2 border-indigo-600 text-indigo-700" : "text-slate-500"}`}>{value} volunteers <span className="ml-1 rounded-full bg-slate-100 px-2 py-0.5">{rows.filter((row) => row.approval_status === (value === "active" ? "approved" : "pending")).length}</span></button>)}</div>
    {error && <p role="alert" className="rounded-xl bg-red-50 p-4 text-sm text-red-700">{error}</p>}
    {loading ? <div className="flex justify-center py-16"><Loader2 className="animate-spin text-indigo-600"/></div> : visible.length === 0 ? <div className="rounded-2xl border border-dashed bg-white py-16 text-center text-slate-500"><Users className="mx-auto mb-3"/><p>No {tab} volunteers found.</p></div> : <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">{visible.map((v) => <article key={v.id} onClick={() => setSelected(v)} onKeyDown={(event) => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); setSelected(v); } }} role="button" tabIndex={0} className="cursor-pointer rounded-2xl border bg-white p-5 shadow-sm hover:border-indigo-300 hover:shadow-md"><div className="flex items-center justify-between"><h2 className="font-bold text-slate-900">{v.username || `Volunteer #${v.user_id}`}</h2><span className={`rounded-full px-3 py-1 text-xs font-semibold ${tab === "active" ? "bg-emerald-50 text-emerald-700" : "bg-amber-50 text-amber-700"}`}>{tab === "active" ? "Active" : "Pending"}</span></div><p className="mt-3 text-sm text-slate-600">{v.area_name}, {v.district}, {v.state} · {v.pincode}</p><p className="mt-1 text-sm text-slate-500">{v.phone_number} · {v.availability}</p><p className="mt-3 text-xs font-semibold text-indigo-600">View full details</p></article>)}</div>}
    {selected && <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/50 p-4" onMouseDown={(event) => { if (event.target === event.currentTarget) setSelected(null); }}><section role="dialog" aria-modal="true" aria-labelledby="volunteer-application-title" className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-2xl bg-white p-6 shadow-2xl"><div className="flex items-start justify-between"><div><p className="text-sm font-semibold uppercase tracking-wider text-indigo-600">{tab === "pending" ? "Pending application" : "Active volunteer"}</p><h2 id="volunteer-application-title" className="mt-1 text-2xl font-bold text-slate-900">{selected.username || `Volunteer #${selected.user_id}`}</h2></div><button aria-label="Close" onClick={() => setSelected(null)} className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"><X/></button></div><dl className="mt-6 grid gap-4 sm:grid-cols-2">{fields.map(([label, value], index) => { const Icon = fieldIcons[index]; return <div key={label} className="rounded-xl bg-slate-50 p-4"><dt className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-500"><Icon size={15}/>{label}</dt><dd className="mt-2 break-words text-sm font-medium text-slate-900">{value}</dd></div>; })}</dl><div className="mt-6 flex justify-end gap-2"><button onClick={() => setSelected(null)} className="rounded-lg border px-4 py-2 text-sm font-semibold">Close</button>{tab === "pending" && <><button onClick={() => { void review(selected.id, "rejected"); setSelected(null); }} className="inline-flex items-center gap-1 rounded-lg bg-red-50 px-3 py-2 text-sm font-semibold text-red-700"><X size={15}/> Reject</button><button onClick={() => { void review(selected.id, "approved"); setSelected(null); }} className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-3 py-2 text-sm font-semibold text-white"><Check size={15}/> Approve</button></>}</div></section></div>}
  </section>;
}
