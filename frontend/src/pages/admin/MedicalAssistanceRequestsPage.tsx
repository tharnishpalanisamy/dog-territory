import { useEffect, useState } from "react";
import { AlertCircle, ChevronLeft, ChevronRight, HeartPulse } from "lucide-react";
import api from "../../lib/api";

type RequestRow = { id: number; dog_id: number | null; work_assignment_id: number; requested_by: number; issue_type: string; severity: string; description: string; image_references: string[]; status: "pending" | "approved" | "rejected"; review_notes: string | null; created_at: string; medical_assignment_id: number | null };
type PageData = { items: RequestRow[]; total: number; limit: number; offset: number };

export default function MedicalAssistanceRequestsPage() {
  const [data, setData] = useState<PageData>({ items: [], total: 0, limit: 20, offset: 0 });
  const [status, setStatus] = useState("");
  const [severity, setSeverity] = useState("");
  const [selected, setSelected] = useState<RequestRow | null>(null);
  const [notes, setNotes] = useState("");
  const [clinicId, setClinicId] = useState("");
  const [vetId, setVetId] = useState("");
  const [clinics, setClinics] = useState<{id:number;name:string;is_active:boolean}[]>([]);
  const [vets, setVets] = useState<{id:number;full_name:string;clinic_id:number|null}[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function load(offset = data.offset) {
    setError("");
    try {
      const [response, clinicResponse, vetResponse] = await Promise.all([
        api.get<PageData>("/medical-assistance-requests/", { params: { status: status || undefined, severity: severity || undefined, limit: data.limit, offset } }),
        api.get<{items:{id:number;name:string;is_active:boolean}[]}>("/clinics/", { params: { is_active: true, limit: 100 } }),
        api.get<{id:number;full_name:string;clinic_id:number}[]>("/veterinarians/", { params: { approval_status: "approved", limit: 100 } }),
      ]);
      setData(response.data); setClinics(clinicResponse.data.items); setVets(vetResponse.data);
    } catch { setError("Unable to load medical assistance requests. Please try again."); }
  }
  useEffect(() => { void load(0); }, [status, severity]);

  async function review(decision: "approve" | "reject") {
    if (!selected) return;
    if (decision === "reject" && !notes.trim()) { setError("Enter a reason before rejecting this request."); return; }
    setBusy(true); setError("");
    try {
      await api.patch(`/medical-assistance-requests/${selected.id}/${decision}`, { review_notes: notes.trim() || null });
      setSelected(null); setNotes(""); await load();
    } catch { setError("Unable to update the request. Check its current status and try again."); }
    finally { setBusy(false); }
  }
  async function createMedicalAssignment() {
    if (!selected || !clinicId) return;
    setBusy(true); setError("");
    try {
      await api.post(`/medical-assistance-requests/${selected.id}/medical-assignment`, { clinic_id: Number(clinicId), veterinarian_id: vetId ? Number(vetId) : null, mode: "clinic" });
      setSelected(null); setClinicId(""); setVetId(""); await load();
    } catch { setError("Unable to create the medical assignment. Verify the selected clinic and veterinarian."); }
    finally { setBusy(false); }
  }

  return <div className="space-y-5">
    <header><p className="text-xs font-bold tracking-widest text-indigo-500">ADMIN WORKSPACE</p><h1 className="mt-1 text-2xl font-bold text-[#101d43]">Medical assistance requests</h1><p className="mt-1 text-sm text-slate-500">Review care requests submitted by volunteers.</p></header>
    {error && <p role="alert" className="rounded-xl bg-red-50 p-3 text-sm text-red-700"><AlertCircle className="mr-2 inline" size={16}/>{error}</p>}
    <section className="flex flex-wrap gap-3 rounded-xl border border-slate-200 bg-white p-4"><label className="text-xs font-semibold text-slate-600">Status<select value={status} onChange={(event)=>setStatus(event.target.value)} className="ml-2 rounded-lg border border-slate-200 p-2"><option value="">All</option><option value="pending">Pending</option><option value="approved">Approved</option><option value="rejected">Rejected</option></select></label><label className="text-xs font-semibold text-slate-600">Severity<select value={severity} onChange={(event)=>setSeverity(event.target.value)} className="ml-2 rounded-lg border border-slate-200 p-2"><option value="">All</option><option value="low">Low</option><option value="medium">Medium</option><option value="high">High</option><option value="critical">Critical</option></select></label></section>
    <section className="overflow-hidden rounded-xl border border-slate-200 bg-white">
      {data.items.length ? data.items.map((item)=><button key={item.id} onClick={()=>{setSelected(item);setNotes(item.review_notes??"");setClinicId("");setVetId("");}} className="flex w-full items-start gap-3 border-b border-slate-100 p-4 text-left hover:bg-slate-50"><HeartPulse className={item.severity === "critical" ? "mt-1 text-red-600" : "mt-1 text-rose-500"} size={18}/><span className="min-w-0 flex-1"><span className="flex flex-wrap items-center gap-2 font-semibold text-[#101d43]">Request #{item.id}<span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs">{item.status}</span><span className={`rounded-full px-2 py-0.5 text-xs ${item.severity === "critical" ? "bg-red-100 text-red-800" : "bg-amber-50 text-amber-800"}`}>{item.severity}</span></span><span className="mt-1 block truncate text-sm text-slate-600">{item.issue_type} · Assignment #{item.work_assignment_id} · Dog {item.dog_id ?? "unknown"}</span><span className="mt-1 block text-xs text-slate-400">Volunteer #{item.requested_by} · {new Date(item.created_at).toLocaleString()}</span></span><ChevronRight size={18} className="mt-2 text-slate-400"/></button>) : <p className="p-8 text-center text-sm text-slate-500">No requests match these filters.</p>}
      <div className="flex items-center justify-between border-t border-slate-100 p-3 text-xs text-slate-500"><span>{data.total} total · showing {data.items.length}</span><div className="flex gap-2"><button disabled={!data.offset} onClick={()=>void load(Math.max(0,data.offset-data.limit))} className="rounded border p-2 disabled:opacity-40"><ChevronLeft size={14}/></button><button disabled={data.offset+data.items.length>=data.total} onClick={()=>void load(data.offset+data.limit)} className="rounded border p-2 disabled:opacity-40"><ChevronRight size={14}/></button></div></div>
    </section>
    {selected && <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/40 p-4" role="dialog" aria-modal="true"><section className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-2xl bg-white p-6 shadow-2xl"><div className="flex justify-between"><div><p className="text-xs font-bold tracking-wider text-indigo-500">REQUEST #{selected.id}</p><h2 className="mt-1 text-xl font-bold text-[#101d43]">{selected.issue_type} · {selected.severity}</h2><p className="text-xs text-slate-500">Dog #{selected.dog_id ?? "unknown"} · Original assignment #{selected.work_assignment_id} · Volunteer #{selected.requested_by}</p></div><button onClick={()=>setSelected(null)} className="text-sm text-slate-500">Close</button></div><p className="mt-5 whitespace-pre-wrap rounded-xl bg-slate-50 p-4 text-sm text-slate-700">{selected.description}</p>{selected.image_references.map((image)=><a className="mr-3 text-indigo-600 underline" key={image} href={image.startsWith("/") ? `${window.location.protocol}//${window.location.hostname}:8000${image}` : image} target="_blank" rel="noreferrer">View image</a>)}
      {selected.status === "pending" && <><label className="mt-4 block text-xs font-semibold text-slate-600">Review notes<textarea value={notes} onChange={(event)=>setNotes(event.target.value)} rows={3} className="mt-1 block w-full rounded-lg border border-slate-200 p-3 text-sm"/></label><div className="mt-3 flex justify-end gap-2"><button disabled={busy} onClick={()=>void review("reject")} className="rounded-lg border border-red-200 px-4 py-2 text-sm font-semibold text-red-700 disabled:opacity-50">Reject</button><button disabled={busy} onClick={()=>void review("approve")} className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50">Approve</button></div></>}
      {selected.status === "approved" && !selected.medical_assignment_id && <div className="mt-5 space-y-3 border-t pt-4"><h3 className="font-semibold text-[#101d43]">Create medical assignment</h3><label className="block text-xs font-semibold text-slate-600">Clinic<select value={clinicId} onChange={(event)=>{setClinicId(event.target.value);setVetId("");}} className="mt-1 block w-full rounded-lg border p-2"><option value="">Select active clinic</option>{clinics.map((clinic)=><option key={clinic.id} value={clinic.id}>{clinic.name}</option>)}</select></label><label className="block text-xs font-semibold text-slate-600">Approved veterinarian (optional)<select value={vetId} onChange={(event)=>setVetId(event.target.value)} className="mt-1 block w-full rounded-lg border p-2"><option value="">Leave unassigned</option>{vets.filter((vet)=>!clinicId || vet.clinic_id===Number(clinicId)).map((vet)=><option key={vet.id} value={vet.id}>{vet.full_name}</option>)}</select></label><button disabled={busy || !clinicId} onClick={()=>void createMedicalAssignment()} className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50">Create medical assignment</button></div>}
      {selected.medical_assignment_id && <p className="mt-4 font-semibold text-emerald-700">Medical assignment #{selected.medical_assignment_id} created.</p>}
    </section></div>}
  </div>;
}
