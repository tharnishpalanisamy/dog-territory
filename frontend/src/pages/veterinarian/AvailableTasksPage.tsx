import { useCallback, useEffect, useState } from "react";
import axios from "axios";
import { ArrowRight, Building2, MapPin, PawPrint, RefreshCw, Stethoscope } from "lucide-react";
import { Link } from "react-router-dom";
import api from "../../lib/api";

type MedicalAssignment = {
  id: number;
  title: string;
  description: string;
  dog_id: number | null;
  dog: { dog_code: string; area_name: string; district: string; state: string; pincode: string; estimated_age: number | null; color: string | null; description: string | null } | null;
  clinic: { name: string; address: string; city: string; state: string; pincode: string; phone: string; email: string | null } | null;
  provisional_dog: { area_name: string; pincode: string; estimated_age: number | null; color: string | null; medical_condition: string; medical_notes: string | null; images: string[] } | null;
};

const errorMessage = (error: unknown) => axios.isAxiosError(error) ? String(error.response?.data?.detail ?? "Available cases could not be loaded.") : "Available cases could not be loaded.";

export default function AvailableTasksPage() {
  const [items, setItems] = useState<MedicalAssignment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState<number | null>(null);
  const [retry, setRetry] = useState(0);

  const refresh = useCallback(async () => {
    setLoading(true); setError("");
    try {
      const response = await api.get<MedicalAssignment[]>("/medical-assignments/available", { params: { limit: 100 } });
      setItems(response.data);
    } catch (requestError: unknown) { setError(errorMessage(requestError)); }
    finally { setLoading(false); }
  }, [retry]);

  useEffect(() => { void refresh(); }, [refresh]);

  const claim = async (item: MedicalAssignment) => {
    setBusy(item.id); setError("");
    try {
      await api.patch(`/medical-assignments/${item.id}/claim`);
      await refresh();
    } catch (requestError: unknown) { setError(axios.isAxiosError(requestError) ? String(requestError.response?.data?.detail ?? "This assignment could not be claimed.") : "This assignment could not be claimed."); }
    finally { setBusy(null); }
  };

  return <section className="mx-auto max-w-6xl space-y-6">
    <header className="flex flex-wrap items-end justify-between gap-4"><div><p className="text-sm font-semibold uppercase tracking-wide text-teal-700">Veterinary workspace</p><h1 className="mt-2 text-3xl font-bold text-slate-900">Available Tasks</h1><p className="mt-2 text-slate-600">Review unclaimed medical cases at your clinic and claim a case to begin care.</p></div><button onClick={() => setRetry(value => value + 1)} className="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50"><RefreshCw size={16}/>Refresh</button></header>
    <div className="rounded-2xl border border-teal-100 bg-teal-50 p-4"><div className="flex items-start gap-3"><div className="rounded-xl bg-white p-2 text-teal-700"><Stethoscope size={21}/></div><div><h2 className="font-semibold text-slate-900">New work to claim</h2><p className="mt-1 text-sm text-slate-600">These assignments were created by the care team and are not yet accepted by a veterinarian.</p></div></div></div>
    {error && <div role="alert" className="rounded-xl bg-red-50 p-4 text-red-700"><p>{error}</p><button onClick={() => setRetry(value => value + 1)} className="mt-2 text-sm font-semibold underline">Try again</button></div>}
    {loading ? <div role="status" className="grid gap-4 md:grid-cols-2"><div className="h-64 animate-pulse rounded-2xl bg-white"/><div className="h-64 animate-pulse rounded-2xl bg-white"/></div> : !error && items.length === 0 ? <div className="rounded-2xl border border-dashed border-slate-300 bg-white px-6 py-14 text-center"><PawPrint className="mx-auto text-teal-700" size={30}/><h2 className="mt-3 font-semibold text-slate-900">No available cases</h2><p className="mt-1 text-sm text-slate-500">New medical cases for your clinic will appear here.</p></div> : !error && <div className="grid items-start gap-4 lg:grid-cols-2">{items.map(item => <article key={item.id} className="space-y-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-start justify-between gap-3"><div><span className="rounded-full bg-amber-50 px-2.5 py-1 text-xs font-semibold text-amber-800">Awaiting claim</span><h2 className="mt-3 text-lg font-bold text-slate-900">{item.title}</h2><p className="mt-1 text-sm leading-6 text-slate-700">{item.description}</p></div><span className="text-xs text-slate-500">Case #{item.id}</span></div>
      {item.dog && <div className="rounded-xl bg-slate-50 p-4"><h3 className="flex items-center gap-2 font-semibold text-slate-900"><PawPrint size={16}/>Dog {item.dog.dog_code}</h3><p className="mt-2 flex items-center gap-2 text-sm text-slate-600"><MapPin size={15}/>{[item.dog.area_name, item.dog.district, item.dog.state, item.dog.pincode].filter(Boolean).join(", ")}</p><p className="mt-1 text-sm text-slate-600">{[item.dog.estimated_age != null ? `About ${item.dog.estimated_age} years old` : null, item.dog.color].filter(Boolean).join(" · ")}</p>{item.dog.description && <p className="mt-2 text-sm text-slate-700">{item.dog.description}</p>}</div>}
      {item.provisional_dog && <div className="rounded-xl bg-amber-50 p-4"><h3 className="flex items-center gap-2 font-semibold text-slate-900"><PawPrint size={16}/>Provisional dog</h3><p className="mt-2 flex items-center gap-2 text-sm text-slate-600"><MapPin size={15}/>{item.provisional_dog.area_name}, {item.provisional_dog.pincode}</p><p className="mt-2 text-sm font-medium capitalize text-amber-900">Medical issue: {item.provisional_dog.medical_condition}</p>{item.provisional_dog.medical_notes && <p className="mt-1 text-sm text-slate-700">{item.provisional_dog.medical_notes}</p>}<p className="mt-1 text-sm text-slate-600">{[item.provisional_dog.estimated_age != null ? `About ${item.provisional_dog.estimated_age} years old` : null, item.provisional_dog.color].filter(Boolean).join(" · ")}</p>{item.provisional_dog.images.length > 0 && <div className="mt-3 flex gap-2">{item.provisional_dog.images.map((src, index) => <img key={`${src}-${index}`} src={`${window.location.protocol}//${window.location.hostname}:8000${src}`} alt="Dog" className="h-20 w-20 rounded-lg object-cover"/>)}</div>}</div>}
      {item.clinic && <div className="rounded-xl border border-slate-200 p-4"><h3 className="flex items-center gap-2 font-semibold text-slate-900"><Building2 size={16}/>{item.clinic.name}</h3><p className="mt-2 flex items-start gap-2 text-sm text-slate-600"><MapPin className="mt-0.5 shrink-0" size={15}/>{item.clinic.address}, {item.clinic.city}, {item.clinic.state} {item.clinic.pincode}</p><p className="mt-1 text-sm text-slate-600">{item.clinic.phone}{item.clinic.email ? ` · ${item.clinic.email}` : ""}</p></div>}
      <div className="flex items-center justify-between border-t border-slate-100 pt-4"><span className="text-xs text-slate-500">Medical assignment #{item.id}</span><button disabled={busy === item.id} onClick={() => void claim(item)} className="inline-flex items-center gap-2 rounded-lg bg-teal-700 px-4 py-2.5 text-sm font-semibold text-white hover:bg-teal-800 disabled:cursor-wait disabled:opacity-60">{busy === item.id ? "Claiming…" : "Claim assignment"}<ArrowRight size={16}/></button></div>
    </article>)}</div>}
    {!loading && !error && items.length > 0 && <p className="text-center text-xs text-slate-500">Claimed assignments move to <Link className="font-semibold text-teal-700" to="/veterinarian/medical-care">Medical care</Link>.</p>}
  </section>;
}
