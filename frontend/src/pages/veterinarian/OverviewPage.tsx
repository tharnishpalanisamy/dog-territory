
import { useEffect, useState } from "react";
import { useAuth } from "../../hooks/useAuth";
import api from "../../lib/api";
import { PageHeader, StatCard } from "../../components/app/shared/Shared";
import DogsToExamine from "../../components/app/veterinarian/DogsToExamine";
import UpcomingCare from '../../components/app/veterinarian/UpcomingCare'
import RecentMedicalRecords from "../../components/app/veterinarian/RecentMedicalRecords";

export default function OverviewPage() {
  const { user } = useAuth();
  const [clinic, setClinic] = useState<{ name: string; address: string; city: string; state: string; pincode: string; phone: string; email: string | null } | null>(null);
  const [clinicError, setClinicError] = useState("");

  useEffect(() => {
    api.get("/veterinarians/me").then(({ data }) => api.get(`/clinics/${data.clinic_id}`)).then(({ data }) => setClinic(data)).catch(() => setClinicError("Clinic information is currently unavailable."));
  }, []);

  if (!user) return null;

  return (
    <>
      <PageHeader
        eyebrow="VETERINARY WORKSPACE"
        title={`Welcome back, ${user?.username ?? "Veterinarian"}`}
        description="Monitor your patients and manage their healthcare."
      />

      <div className="stats-grid">
        <StatCard
          label="Assigned dogs"
          value="12"
          icon="🐕"
          footnote="Under your care"
        />

        <StatCard
          label="Pending examinations"
          value="04"
          icon="🩺"
          footnote="Awaiting examination"
        />

        <StatCard
          label="Ongoing treatments"
          value="03"
          icon="💊"
          footnote="Currently treating"
        />

        <StatCard
          label="Vaccinations due"
          value="06"
          icon="💉"
          footnote="Require attention"
        />
      </div>

      <div className="mt-6">
        {clinic && <section className="rounded-2xl border border-slate-200 bg-white p-5"><p className="text-xs font-bold uppercase tracking-wider text-indigo-600">Your clinic</p><h2 className="mt-1 text-xl font-bold text-slate-900">{clinic.name}</h2><p className="mt-3 text-sm text-slate-600">{clinic.address}, {clinic.city}, {clinic.state} {clinic.pincode}</p><p className="mt-1 text-sm text-slate-600">{clinic.phone}{clinic.email ? ` · ${clinic.email}` : ""}</p></section>}
        {clinicError && <p role="status" className="rounded-xl bg-slate-100 p-4 text-sm text-slate-600">{clinicError}</p>}
      </div>

      <div className="mt-6">
        <DogsToExamine />
      </div>

      <div className="mt-6">
        <UpcomingCare />
      </div>

      <div className="mt-6">
        <RecentMedicalRecords />
      </div>
    </>
  );
}
