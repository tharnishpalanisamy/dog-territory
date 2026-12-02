import { useEffect, useState } from "react";
import { useAuth } from "../../hooks/useAuth";
import api from "../../lib/api";
import { PageHeader, StatCard } from "../../components/app/shared/Shared";
import DogsToExamine from "../../components/app/veterinarian/DogsToExamine";
import UpcomingCare from "../../components/app/veterinarian/UpcomingCare";
import RecentMedicalRecords from "../../components/app/veterinarian/RecentMedicalRecords";

export interface MedicalAssignment {
  id: number;
  dog_id: number | null;
  title: string;
  description: string;
  status: string;
  created_at: string;
  claimed_at: string | null;
  completed_at: string | null;
  provisional_dog: {
    id: number;
    area_name: string;
    pincode: string;
    medical_condition: string;
    medical_notes: string | null;
  } | null;
}

export interface VeterinarianStatistics {
  assigned_dogs: number;
  pending: number;
  ongoing: number;
  completed: number;
}

export function formatAssignmentDate(date: string | null) {
  if (!date) return "Date not scheduled";
  return new Intl.DateTimeFormat(undefined, { dateStyle: "medium" }).format(new Date(date));
}

export default function OverviewPage() {
  const { user } = useAuth();
  const [clinic, setClinic] = useState<{ name: string; address: string; city: string; state: string; pincode: string; phone: string; email: string | null } | null>(null);
  const [clinicError, setClinicError] = useState("");
  const [statistics, setStatistics] = useState<VeterinarianStatistics>({ assigned_dogs: 0, pending: 0, ongoing: 0, completed: 0 });
  const [assignments, setAssignments] = useState<MedicalAssignment[]>([]);

  useEffect(() => {
    let active = true;
    Promise.all([
      api.get<VeterinarianStatistics>("/veterinarians/get-statistics"),
      api.get<MedicalAssignment[]>("/medical-assignments", { params: { limit: 100 } }),
      api.get("/veterinarians/me"),
    ]).then(async ([statsResponse, assignmentsResponse, veterinarianResponse]) => {
      if (!active) return;
      setStatistics(statsResponse.data);
      setAssignments(assignmentsResponse.data);
      const clinicId = veterinarianResponse.data.clinic_id;
      if (clinicId) {
        try {
          const clinicResponse = await api.get(`/clinics/${clinicId}`);
          if (active) setClinic(clinicResponse.data);
        } catch {
          if (active) setClinicError("Clinic information is currently unavailable.");
        }
      }
    }).catch(() => {
      if (active) setClinicError("Veterinarian dashboard information is currently unavailable.");
    });
    return () => { active = false; };
  }, []);

  if (!user) return null;

  const pendingAssignments = assignments.filter((item) => item.status === "open" || item.status === "claimed");
  const upcomingAssignments = assignments.filter((item) => item.status === "in_progress" || item.status === "ready_for_pickup");

  return (
    <>
      <PageHeader eyebrow="VETERINARY WORKSPACE" title={`Welcome back, ${user.username ?? "Veterinarian"}`} description="Monitor your patients and manage their healthcare." />
      <div className="stats-grid">
        <StatCard label="Assigned dogs" value={String(statistics.assigned_dogs)} icon="🐕" footnote="Under your care" />
        <StatCard label="Pending examinations" value={String(statistics.pending)} icon="🩺" footnote="Awaiting examination" />
        <StatCard label="Ongoing treatments" value={String(statistics.ongoing)} icon="💊" footnote="Currently treating" />
        <StatCard label="Completed assignments" value={String(statistics.completed)} icon="✅" footnote="Care completed" />
      </div>
      <div className="mt-6">
        {clinic && <section className="rounded-2xl border border-slate-200 bg-white p-5"><p className="text-xs font-bold uppercase tracking-wider text-indigo-600">Your clinic</p><h2 className="mt-1 text-xl font-bold text-slate-900">{clinic.name}</h2><p className="mt-3 text-sm text-slate-600">{clinic.address}, {clinic.city}, {clinic.state} {clinic.pincode}</p><p className="mt-1 text-sm text-slate-600">{clinic.phone}{clinic.email ? ` · ${clinic.email}` : ""}</p></section>}
        {clinicError && <p role="status" className="rounded-xl bg-slate-100 p-4 text-sm text-slate-600">{clinicError}</p>}
      </div>
      <div className="mt-6"><DogsToExamine assignments={pendingAssignments} /></div>
      <div className="mt-6"><UpcomingCare assignments={upcomingAssignments} /></div>
      <div className="mt-6"><RecentMedicalRecords /></div>
    </>
  );
}
