import { useCallback, useEffect, useState } from "react";
import axios from "axios";
import { ArrowRight, HeartPulse, RefreshCw } from "lucide-react";
import { Link } from "react-router-dom";
import api from "../../lib/api";

type MedicalAssignment = {
  id: number;
  title: string;
  description: string;
  status: string;
  dog_id: number | null;
  dog: { id: number; dog_code: string; area_name: string; district: string; state: string; pincode: string; estimated_age: number | null; color: string | null; description: string | null } | null;
  clinic: { name: string; address: string; city: string; state: string; pincode: string; phone: string; email: string | null } | null;
  provisional_dog: { area_name: string; pincode: string; estimated_age: number | null; color: string | null; medical_condition: string; medical_notes: string | null; images: string[] } | null;
};

const errorMessage = (error: unknown, fallback: string) => axios.isAxiosError(error) ? String(error.response?.data?.detail ?? fallback) : fallback;

export default function MedicalCarePage() {
  const [items, setItems] = useState<MedicalAssignment[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [retry, setRetry] = useState(0);
  const [busy, setBusy] = useState<number | null>(null);
  const [notes, setNotes] = useState<Record<number, string>>({});
  const [vaccinationDates, setVaccinationDates] = useState<Record<number, string>>({});
  const [boosterDates, setBoosterDates] = useState<Record<number, string>>({});

  const refresh = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const response = await api.get<MedicalAssignment[]>("/medical-assignments", { params: { limit: 100 } });
      setItems(response.data);
    } catch (requestError: unknown) {
      setError(errorMessage(requestError, "Your medical assignments could not be loaded."));
    } finally {
      setLoading(false);
    }
  }, [retry]);

  useEffect(() => { void refresh(); }, [refresh]);

  const transition = async (item: MedicalAssignment, action: string) => {
    setBusy(item.id); setError("");
    try { await api.patch(`/medical-assignments/${item.id}/${action}`); await refresh(); }
    catch (requestError: unknown) { setError(errorMessage(requestError, "The assignment could not be updated.")); }
    finally { setBusy(null); }
  };
  const saveUpdate = async (item: MedicalAssignment, type: "diagnosis" | "treatment") => {
    const description = notes[item.id]?.trim();
    if (!description) { setError("Enter a diagnosis or treatment note first."); return; }
    setBusy(item.id); setError("");
    try { await api.post(`/medical-assignments/${item.id}/updates`, { update_type: type, description }); setNotes(current => ({ ...current, [item.id]: "" })); await refresh(); }
    catch (requestError: unknown) { setError(errorMessage(requestError, "The medical note could not be saved.")); }
    finally { setBusy(null); }
  };
  const saveVaccination = async (item: MedicalAssignment) => {
    const date = vaccinationDates[item.id];
    if (!date) { setError("Enter the administered vaccination date."); return; }
    setBusy(item.id); setError("");
    try {
      await api.post("/veterinary-record/", { medical_assignment_id: item.id, diagnosis: notes[item.id]?.trim() || "Veterinary examination completed", vaccination_administered: true, vaccination_date: new Date(`${date}T00:00:00`).toISOString(), next_booster_due_date: boosterDates[item.id] ? new Date(`${boosterDates[item.id]}T00:00:00`).toISOString() : null });
      await refresh();
    } catch (requestError: unknown) { setError(errorMessage(requestError, "Vaccination record could not be saved.")); }
    finally { setBusy(null); }
  };

  return (
    <section className="mx-auto max-w-5xl space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div><p className="text-sm font-semibold uppercase tracking-wide text-teal-700">Veterinary workspace</p><h1 className="mt-2 text-3xl font-bold text-slate-900">Medical care</h1><p className="mt-2 text-slate-600">Assignments claimed by or assigned to you.</p></div>
        <Link to="/veterinarian/tasks" className="rounded-lg border border-teal-200 bg-white px-4 py-2.5 text-sm font-semibold text-teal-800 hover:bg-teal-50">Browse available tasks</Link>
      </header>
      {error && <div role="alert" className="rounded-xl bg-red-50 p-4 text-red-700"><p>{error}</p><button onClick={() => setRetry(value => value + 1)} className="mt-2 inline-flex items-center gap-2 text-sm font-semibold"><RefreshCw size={15}/>Try again</button></div>}
      {loading ? <p role="status" className="py-12 text-center text-slate-500">Loading your assignments…</p> : !error && items.length === 0 ? <div className="rounded-2xl border border-dashed border-slate-300 bg-white px-6 py-14 text-center"><HeartPulse className="mx-auto text-teal-700" size={30}/><h2 className="mt-3 font-semibold text-slate-900">No assignments in your care</h2><p className="mt-1 text-sm text-slate-500">Claim an available case to see it here.</p><Link to="/veterinarian/tasks" className="mt-4 inline-flex items-center gap-2 text-sm font-semibold text-teal-700">Browse available tasks <ArrowRight size={16}/></Link></div> : !error && <div className="space-y-4">{items.map(item => <article key={item.id} className="space-y-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="flex flex-wrap items-start justify-between gap-3"><div><div className="flex flex-wrap items-center gap-2"><h2 className="text-lg font-bold text-slate-900">{item.title}</h2><span className="rounded-full bg-teal-50 px-2.5 py-1 text-xs font-semibold capitalize text-teal-800">{item.status.replaceAll("_", " ")}</span></div><p className="mt-2 text-sm text-slate-700">{item.description}</p></div><div className="flex items-center gap-3"><span className="text-xs text-slate-500">Case #{item.id}</span>{item.status === "claimed" && <button disabled={busy === item.id} onClick={() => void transition(item, "start")} className="rounded-lg bg-teal-700 px-3 py-2 text-sm font-semibold text-white disabled:opacity-50">Start examination</button>}{item.status === "in_progress" && <button disabled={busy === item.id} onClick={() => void transition(item, "ready-for-pickup")} className="rounded-lg bg-teal-700 px-3 py-2 text-sm font-semibold text-white disabled:opacity-50">Mark care complete</button>}</div></div>
        {item.dog && <div className="rounded-xl bg-slate-50 p-4"><h3 className="font-semibold text-slate-900">Dog {item.dog.dog_code}</h3><p className="mt-1 text-sm text-slate-600">{[item.dog.area_name, item.dog.district, item.dog.state, item.dog.pincode].filter(Boolean).join(", ")}</p><p className="mt-1 text-sm text-slate-600">{[item.dog.estimated_age != null ? `About ${item.dog.estimated_age} years old` : null, item.dog.color].filter(Boolean).join(" · ")}</p>{item.dog.description && <p className="mt-2 text-sm text-slate-700">{item.dog.description}</p>}</div>}
        {item.provisional_dog && <div className="rounded-xl bg-amber-50 p-4"><h3 className="font-semibold text-slate-900">Provisional dog · {item.provisional_dog.area_name}, {item.provisional_dog.pincode}</h3><p className="mt-1 text-sm capitalize text-slate-700">Medical issue: {item.provisional_dog.medical_condition}{item.provisional_dog.medical_notes ? ` · ${item.provisional_dog.medical_notes}` : ""}</p><p className="mt-1 text-sm text-slate-600">{[item.provisional_dog.estimated_age != null ? `About ${item.provisional_dog.estimated_age} years old` : null, item.provisional_dog.color].filter(Boolean).join(" · ")}</p>{item.provisional_dog.images.length > 0 && <div className="mt-3 flex gap-2">{item.provisional_dog.images.map((src, index) => <img key={`${src}-${index}`} src={`${window.location.protocol}//${window.location.hostname}:8000${src}`} alt="Dog" className="h-20 w-20 rounded-lg object-cover"/>)}</div>}</div>}
        {item.clinic && <div className="rounded-xl border border-slate-200 p-4"><h3 className="font-semibold text-slate-900">{item.clinic.name}</h3><p className="mt-1 text-sm text-slate-600">{item.clinic.address}, {item.clinic.city}, {item.clinic.state} {item.clinic.pincode}</p><p className="mt-1 text-sm text-slate-600">{item.clinic.phone}{item.clinic.email ? ` · ${item.clinic.email}` : ""}</p></div>}
        {item.status === "in_progress" && <><div className="grid gap-2 sm:grid-cols-[1fr_auto_auto]"><input aria-label="Diagnosis or treatment note" className="rounded-lg border border-slate-200 px-3 py-2 text-sm" placeholder="Examination or diagnosis" value={notes[item.id] ?? ""} onChange={event => setNotes(current => ({ ...current, [item.id]: event.target.value }))}/><button disabled={busy === item.id} onClick={() => void saveUpdate(item, "diagnosis")} className="rounded-lg border border-slate-200 px-3 py-2 text-sm disabled:opacity-50">Save diagnosis</button><button disabled={busy === item.id} onClick={() => void saveUpdate(item, "treatment")} className="rounded-lg border border-slate-200 px-3 py-2 text-sm disabled:opacity-50">Save treatment</button></div><div className="flex flex-wrap items-end gap-3 rounded-xl border border-teal-100 bg-teal-50 p-3"><label className="grid gap-1 text-xs text-slate-600">Vaccination date<input type="date" className="rounded-lg border border-slate-200 bg-white px-2 py-2" value={vaccinationDates[item.id] ?? ""} onChange={event => setVaccinationDates(current => ({ ...current, [item.id]: event.target.value }))}/></label><label className="grid gap-1 text-xs text-slate-600">Next booster date<input type="date" className="rounded-lg border border-slate-200 bg-white px-2 py-2" value={boosterDates[item.id] ?? ""} onChange={event => setBoosterDates(current => ({ ...current, [item.id]: event.target.value }))}/></label><button disabled={busy === item.id} onClick={() => void saveVaccination(item)} className="rounded-lg bg-teal-700 px-3 py-2 text-sm font-semibold text-white disabled:opacity-50">Record vaccination</button></div></>}
      </article>)}</div>}
    </section>
  );
}
