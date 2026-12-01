import { useCallback, useEffect, useState } from "react";
import axios from "axios";
import { Link } from "react-router-dom";
import api from "../../lib/api";

/* eslint-disable react-hooks/set-state-in-effect */
const errorMessage = (error: unknown, fallback: string) => axios.isAxiosError(error) ? String(error.response?.data?.detail ?? fallback) : fallback;

type RequestImage = { id: number; image_url: string | null; image_type: string };
type DogRequest = {
  id: number; dog_code: string | null; estimated_age: number | null; color: string | null;
  description: string | null; state: string; district: string; area_name: string; pincode: string;
  medical_condition: string; medical_notes: string | null; collar_status: string; status: string;
  rejection_reason: string | null; work_assignment_id: number | null; dog_id: number | null; images: RequestImage[];
  submitted_by: number;
  medical_assistance_status?: string | null;
  collar_failure_reason?: string | null;
  submitter_name?: string | null;
  latitude?: number | null;
  longitude?: number | null;
};
type IdentificationAssignment = { id: number; title: string; status: string; task_type: string };

const label = (value: string) => value.replaceAll("_", " ");

export function VolunteerDogCreationPage() {
  const [items, setItems] = useState<DogRequest[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [form, setForm] = useState({ estimated_age: "", color: "", description: "", state: "", district: "", area_name: "", pincode: "", latitude: "", longitude: "", medical_condition: "unknown", medical_notes: "", work_assignment_id: "" });
  const [photos, setPhotos] = useState<File[]>([]);
  const [assignments,setAssignments]=useState<IdentificationAssignment[]>([]);
  const refresh = async () => { const r = await api.get("/dog-creation-requests/mine"); setItems(r.data.items); };
  const refreshAssignments = async () => { const [assigned,available]=await Promise.all([api.get<IdentificationAssignment[]>("/assignments/assigned",{params:{task_type:"dog_identification"}}),api.get<IdentificationAssignment[]>("/assignments/available",{params:{task_type:"dog_identification"}})]); const combined=[...assigned.data,...available.data];setAssignments([...new Map(combined.map(x=>[x.id,x])).values()]); };
  useEffect(() => { void Promise.all([refresh(),refreshAssignments()]).catch(() => setError("Could not load your dog requests or assignments.")); }, []);
  const submit = async (event: React.FormEvent) => {
    event.preventDefault(); setBusy(true); setError("");
    try {
      const body = { ...form, estimated_age: form.estimated_age ? Number(form.estimated_age) : null, latitude: form.latitude ? Number(form.latitude) : null, longitude: form.longitude ? Number(form.longitude) : null, work_assignment_id: form.work_assignment_id ? Number(form.work_assignment_id) : null };
      const created = await api.post<DogRequest>("/dog-creation-requests", body);
      for (const photo of photos) { const data = new FormData(); data.append("file", photo); await api.post(`/dog-creation-requests/${created.data.id}/images?image_type=dog_photo`, data); }
      setForm({ estimated_age: "", color: "", description: "", state: "", district: "", area_name: "", pincode: "", latitude: "", longitude: "", medical_condition: "unknown", medical_notes: "", work_assignment_id: "" }); setPhotos([]); await refresh();
    } catch (e: unknown) { setError(errorMessage(e, "Could not submit the dog request.")); }
    finally { setBusy(false); }
  };
  const attach = async (item: DogRequest, file: File) => {
    const data = new FormData(); data.append("file", file);
    await api.post(`/dog-creation-requests/${item.id}/images?image_type=collar_evidence`, data);
    await api.patch(`/dog-creation-requests/${item.id}/collar`, { status: "attached" }); await refresh();
  };
  const requestVetHelp = async (item: DogRequest) => {
    const description = item.medical_notes?.trim() || window.prompt("Describe the medical concern")?.trim();
    if (!description) return;
    const body = new FormData(); body.append("issue_type", item.medical_condition === "injured" ? "injury" : "illness"); body.append("severity", "medium"); body.append("description", description);
    try { await api.post(`/medical-assistance-requests/dog-creation/${item.id}`, body); window.alert("Veterinary assistance request submitted."); }
    catch (e: unknown) { setError(errorMessage(e, "Could not request veterinary assistance.")); }
  };
  const claimAssignment=async(id:number)=>{try{await api.patch(`/assignments/${id}/claim`);await refreshAssignments();}catch(e:unknown){setError(errorMessage(e,"Could not claim the identification assignment."));}};
  return <section className="mx-auto max-w-5xl space-y-8 p-6">
    <header><p className="text-sm font-semibold uppercase tracking-wide text-indigo-600">Field work</p><h1 className="mt-2 text-3xl font-bold text-slate-900">Dog identification</h1><p className="mt-2 text-slate-600">Register each dog separately. You can submit a dog with or without an assignment.</p></header>
    <form onSubmit={submit} className="grid gap-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm md:grid-cols-2">
      {([["state","State"],["district","District"],["area_name","Area"],["pincode","Pincode"],["estimated_age","Estimated age"],["color","Color"],["latitude","Latitude"],["longitude","Longitude"]] as const).map(([key,title]) => <label key={key} className="grid gap-1 text-sm font-medium text-slate-700">{title}<input className="rounded-lg border border-slate-300 px-3 py-2" value={form[key]} onChange={e=>setForm({...form,[key]:e.target.value})} required={!["estimated_age","latitude","longitude"].includes(key)} /></label>)}
      <label className="grid gap-1 text-sm font-medium text-slate-700 md:col-span-2">Assignment (optional)<select className="rounded-lg border border-slate-300 px-3 py-2" value={form.work_assignment_id} onChange={e=>setForm({...form,work_assignment_id:e.target.value})}><option value="">Independent identification</option>{assignments.filter(a=>["accepted","in_progress"].includes(a.status)).map(a=><option key={a.id} value={a.id}>#{a.id} · {a.title} · {label(a.status)}</option>)}</select></label>
      <label className="grid gap-1 text-sm font-medium text-slate-700">Observation<select className="rounded-lg border border-slate-300 px-3 py-2" value={form.medical_condition} onChange={e=>setForm({...form,medical_condition:e.target.value})}>{["unknown","healthy","sick","injured"].map(x=><option key={x} value={x}>{label(x)}</option>)}</select></label>
      <label className="grid gap-1 text-sm font-medium text-slate-700 md:col-span-2">Description<textarea className="rounded-lg border border-slate-300 px-3 py-2" value={form.description} onChange={e=>setForm({...form,description:e.target.value})}/></label>
      <label className="grid gap-1 text-sm font-medium text-slate-700 md:col-span-2">Medical observations<textarea className="rounded-lg border border-slate-300 px-3 py-2" value={form.medical_notes} onChange={e=>setForm({...form,medical_notes:e.target.value})}/></label>
      <label className="grid gap-1 text-sm font-medium text-slate-700 md:col-span-2">Dog photographs<input type="file" accept="image/jpeg,image/png,image/webp" multiple onChange={e=>setPhotos(Array.from(e.target.files ?? []))}/></label>
      {error && <p role="alert" className="text-sm text-red-700 md:col-span-2">{error}</p>}
      <button disabled={busy} className="rounded-lg bg-indigo-600 px-5 py-3 font-semibold text-white disabled:opacity-50 md:col-span-2">{busy ? "Submitting…" : "Submit dog request"}</button>
    </form>
    <div><h2 className="mb-4 text-xl font-bold text-slate-900">Identification assignments</h2><div className="space-y-3">{assignments.map(a=><article key={a.id} className="flex flex-wrap items-center justify-between gap-3 rounded-xl border bg-white p-4"><div><strong>#{a.id} · {a.title}</strong><p className="text-sm capitalize text-slate-500">{label(a.status)}</p></div><div className="flex gap-2"><Link to={`/volunteer/assignments/${a.id}`} className="rounded-lg border px-3 py-2 text-sm">View report and details</Link>{a.status==="open"&&<button onClick={()=>void claimAssignment(a.id)} className="rounded-lg bg-indigo-600 px-3 py-2 text-sm text-white">Claim</button>}</div></article>)}{assignments.length===0&&<p className="rounded-xl border border-dashed p-5 text-slate-500">No dog identification assignments available.</p>}</div></div>
    <div><h2 className="mb-4 text-xl font-bold text-slate-900">Your requests</h2><div className="space-y-3">{items.map(item=><article key={item.id} className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-200 bg-white p-5"><div><strong>Request #{item.id} · {item.area_name}, {item.pincode}</strong><p className="mt-1 text-sm capitalize text-slate-600">{item.status} · {item.dog_code ?? "Awaiting code"} · Collar {label(item.collar_status)}{item.work_assignment_id ? ` · Assignment #${item.work_assignment_id}` : " · Independent"}</p>{item.collar_failure_reason&&<p className="mt-1 text-sm text-amber-700">Attachment note: {item.collar_failure_reason}</p>}{item.medical_assistance_status&&<p className="mt-1 text-sm capitalize text-amber-700">{item.medical_assistance_status}</p>}{item.rejection_reason && <p className="mt-1 text-sm text-red-700">Reason: {item.rejection_reason}</p>}</div><div className="flex gap-2">{["sick","injured"].includes(item.medical_condition)&&!item.medical_assistance_status&&<button onClick={()=>void requestVetHelp(item)} className="rounded-lg border border-amber-300 px-3 py-2 text-sm">Request vet help</button>}{item.dog_code && item.collar_status !== "attached" && item.status === "pending" && <><button onClick={()=>{const reason=window.prompt("Why could the collar not be attached safely?")?.trim();if(reason)void api.patch(`/dog-creation-requests/${item.id}/collar`,{status:"pending",failure_reason:reason}).then(refresh).catch(()=>setError("Could not save the collar note."));}} className="rounded-lg border px-3 py-2 text-sm">Unable to attach safely</button><label className="cursor-pointer rounded-lg border px-3 py-2 text-sm">Attach collar evidence<input className="sr-only" type="file" accept="image/jpeg,image/png,image/webp" onChange={e=>{const f=e.target.files?.[0];if(f)void attach(item,f).catch(()=>setError("Could not upload collar evidence."));}} /></label></>}</div></article>)}{items.length===0&&<p className="rounded-xl border border-dashed p-6 text-slate-500">No dog requests yet.</p>}</div></div>
  </section>;
}

export function AdminDogCreationPage() {
  const [items,setItems]=useState<DogRequest[]>([]); const [total,setTotal]=useState(0); const [offset,setOffset]=useState(0); const pageSize=20; const [stats,setStats]=useState<Record<string,number>>({}); const [status,setStatus]=useState(""); const [search,setSearch]=useState(""); const [pincode,setPincode]=useState(""); const [area,setArea]=useState(""); const [collar,setCollar]=useState(""); const [source,setSource]=useState(""); const [error,setError]=useState("");
  const refresh=useCallback(async()=>{const [list,summary]=await Promise.all([api.get("/admin/dog-creation-requests",{params:{limit:pageSize,offset,status:status||undefined,search:search||undefined,pincode:pincode||undefined,area:area||undefined,collar_status:collar||undefined,source:source||undefined}}),api.get("/admin/dog-creation-requests/statistics")]);setItems(list.data.items);setTotal(list.data.total);setStats(summary.data);},[status,search,pincode,area,collar,source,offset]);
  useEffect(()=>{void refresh().catch(()=>setError("Could not load dog creation requests."));},[refresh]);
  const act=async(id:number,action:string)=>{let reason:string|undefined;let dogId:number|undefined;if(action==="reject"){reason=window.prompt("Required rejection reason")??undefined;if(!reason?.trim())return;}if(action==="link"){dogId=Number(window.prompt("Registered Dog ID"));if(!dogId)return;}try{if(action==="reserve"||action==="approve")await api.post(`/admin/dog-creation-requests/${id}/reserve-code`);if(action!=="reserve")await api.patch(`/admin/dog-creation-requests/${id}/review?action=${action}${dogId?`&dog_id=${dogId}`:""}`,{reason});await refresh();}catch(e:unknown){setError(errorMessage(e,"Action could not be completed."));}};
  const print=async(id:number)=>{try{await api.patch(`/admin/dog-creation-requests/${id}/collar`,{status:"printed"});await refresh();}catch(e:unknown){setError(errorMessage(e,"Could not update tag status."));}};
  return <section className="mx-auto max-w-6xl space-y-6 p-6"><header><p className="text-sm font-semibold uppercase tracking-wide text-indigo-600">Administration</p><h1 className="mt-2 text-3xl font-bold">Dog creation requests</h1></header>
    <div className="grid grid-cols-2 gap-3 md:grid-cols-4">{Object.entries(stats).map(([key,value])=><div key={key} className="rounded-xl border bg-white p-4"><p className="text-xs uppercase text-slate-500">{label(key)}</p><strong className="text-2xl">{value}</strong></div>)}</div>
    <div className="grid gap-3 rounded-xl border bg-white p-4 sm:grid-cols-2 lg:grid-cols-3"><input aria-label="Search dog requests" placeholder="Search code or area" className="rounded-lg border px-3 py-2" value={search} onChange={e=>setSearch(e.target.value)}/><input aria-label="Pincode" placeholder="Pincode" className="rounded-lg border px-3 py-2" value={pincode} onChange={e=>setPincode(e.target.value)}/><input aria-label="Area" placeholder="Area" className="rounded-lg border px-3 py-2" value={area} onChange={e=>setArea(e.target.value)}/><select aria-label="Request status" className="rounded-lg border px-3 py-2" value={status} onChange={e=>setStatus(e.target.value)}><option value="">All statuses</option>{["pending","approved","rejected","linked"].map(x=><option key={x}>{x}</option>)}</select><select aria-label="Collar status" className="rounded-lg border px-3 py-2" value={collar} onChange={e=>setCollar(e.target.value)}><option value="">All collar statuses</option>{["pending","printed","attached"].map(x=><option key={x}>{x}</option>)}</select><select aria-label="Request source" className="rounded-lg border px-3 py-2" value={source} onChange={e=>setSource(e.target.value)}><option value="">All sources</option><option value="assignment">Assignment based</option><option value="independent">Independent</option></select></div>{error&&<p role="alert" className="text-red-700">{error}</p>}
    <div className="space-y-3">{items.map(item=><article key={item.id} className="rounded-xl border bg-white p-5"><div className="flex flex-wrap items-start justify-between gap-3"><div><strong>Request #{item.id} · {item.area_name}, {item.pincode}</strong><p className="mt-1 text-sm capitalize text-slate-600">{item.work_assignment_id?`Assignment #${item.work_assignment_id}`:"Independent submission"} · {item.status} · {item.medical_condition} · collar {item.collar_status}</p><p className="text-sm text-slate-500">Volunteer: {item.submitter_name??`#${item.submitted_by}`}</p><p>{item.dog_code??"No code reserved"}{item.estimated_age!==null&&item.estimated_age!==undefined?` · estimated age ${item.estimated_age}`:""}{item.color?` · ${item.color}`:""}</p>{item.description&&<p className="mt-1 text-sm">{item.description}</p>}{item.medical_notes&&<p className="mt-1 text-sm text-amber-800">Medical observation: {item.medical_notes}</p>}{item.latitude!==null&&item.latitude!==undefined&&item.longitude!==null&&item.longitude!==undefined&&<p className="mt-1 text-xs text-slate-500">Location: {item.latitude}, {item.longitude}</p>}</div><div className="flex flex-wrap gap-2">{item.status==="pending"&&<><button onClick={()=>void act(item.id,"reserve")} className="rounded-lg border px-3 py-2">Reserve code</button><button onClick={()=>void print(item.id)} className="rounded-lg border px-3 py-2">Mark printed</button><button onClick={()=>void act(item.id,"approve")} className="rounded-lg bg-emerald-600 px-3 py-2 text-white">Approve & register</button><button onClick={()=>void act(item.id,"link")} className="rounded-lg border px-3 py-2">Link existing dog</button><button onClick={()=>void act(item.id,"reject")} className="rounded-lg bg-red-600 px-3 py-2 text-white">Reject</button></>}</div></div><div className="mt-4 flex flex-wrap gap-3">{item.images.map(img=>img.image_url&&<img key={img.id} src={img.image_url.startsWith("http")?img.image_url:`${window.location.protocol}//${window.location.hostname}:8000${img.image_url}`} alt={img.image_type} className="h-24 w-24 rounded-lg object-cover"/>)}</div></article>)}{items.length===0&&<p className="rounded-xl border border-dashed p-6 text-slate-500">No matching dog requests.</p>}<div className="flex items-center justify-between"><span className="text-sm text-slate-500">{total?offset+1:0}–{Math.min(offset+items.length,total)} of {total}</span><div className="flex gap-2"><button disabled={offset===0} onClick={()=>setOffset(Math.max(0,offset-pageSize))} className="rounded-lg border px-3 py-2 disabled:opacity-40">Previous</button><button disabled={offset+pageSize>=total} onClick={()=>setOffset(offset+pageSize)} className="rounded-lg border px-3 py-2 disabled:opacity-40">Next</button></div></div></div>
  </section>;
}
