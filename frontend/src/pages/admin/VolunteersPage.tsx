import { useCallback, useEffect, useState } from "react";
import { Check, Loader2, RefreshCw, Users, X } from "lucide-react";
import api from "../../lib/api";

type Volunteer = {
  id: number;
  user_id: number;
  phone_number: string;
  state: string;
  district: string;
  area_name: string;
  pincode: string;
  availability: string;
  approval_status: "pending" | "approved" | "rejected";
};

export default function AdminVolunteersPage() {
  const [rows, setRows] = useState<Volunteer[]>([]);
  const [tab, setTab] = useState<"active" | "pending">("active");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const response = await api.get<Volunteer[]>("/volunteers/", {
        params: { limit: 100, offset: 0 },
      });
      setRows(response.data);
    } catch {
      setError("Could not load volunteers. Please try again.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { void load(); }, [load]);

  async function review(id: number, status: "approved" | "rejected") {
    try {
      await api.patch(`/volunteers/${id}/approval`, { approval_status: status });
      await load();
    } catch {
      setError("Could not update this volunteer request.");
    }
  }

  const visible = rows.filter((row) => row.approval_status === (tab === "active" ? "approved" : "pending"));
  return <section className="space-y-6">
    <header className="flex flex-wrap items-end justify-between gap-4">
      <div><p className="text-sm font-semibold uppercase tracking-wider text-indigo-600">People who care</p><h1 className="mt-1 text-3xl font-bold text-slate-900">Volunteers</h1><p className="mt-2 text-sm text-slate-500">Manage active volunteers and review new requests.</p></div>
      <button onClick={() => void load()} className="inline-flex items-center gap-2 rounded-xl border bg-white px-4 py-2.5 text-sm font-semibold"><RefreshCw size={16}/> Refresh</button>
    </header>
    <div className="flex gap-2 border-b border-slate-200">
      {(["active", "pending"] as const).map((value) => <button key={value} onClick={() => setTab(value)} className={`px-4 py-3 text-sm font-semibold capitalize ${tab === value ? "border-b-2 border-indigo-600 text-indigo-700" : "text-slate-500"}`}>{value} volunteers <span className="ml-1 rounded-full bg-slate-100 px-2 py-0.5">{rows.filter((row) => row.approval_status === (value === "active" ? "approved" : "pending")).length}</span></button>)}
    </div>
    {error && <p role="alert" className="rounded-xl bg-red-50 p-4 text-sm text-red-700">{error}</p>}
    {loading ? <div className="flex justify-center py-16"><Loader2 className="animate-spin text-indigo-600"/></div> : visible.length === 0 ? <div className="rounded-2xl border border-dashed bg-white py-16 text-center text-slate-500"><Users className="mx-auto mb-3"/><p>No {tab} volunteers found.</p></div> : <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">{visible.map((v) => <article key={v.id} className="rounded-2xl border bg-white p-5 shadow-sm"><div className="flex items-center justify-between"><h2 className="font-bold text-slate-900">Volunteer #{v.user_id}</h2><span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700">Active</span></div><p className="mt-3 text-sm text-slate-600">{v.area_name}, {v.district}, {v.state} · {v.pincode}</p><p className="mt-1 text-sm text-slate-500">{v.phone_number} · {v.availability}</p>{tab === "pending" && <div className="mt-5 flex gap-2"><button onClick={() => void review(v.id, "approved")} className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-3 py-2 text-sm font-semibold text-white"><Check size={15}/> Approve</button><button onClick={() => void review(v.id, "rejected")} className="inline-flex items-center gap-1 rounded-lg bg-red-50 px-3 py-2 text-sm font-semibold text-red-700"><X size={15}/> Reject</button></div>}</article>)}</div>}
  </section>;
}
