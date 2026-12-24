  import { Routes, Route, Navigate } from "react-router-dom";

import AppLayout from "../components/layout/AppLayout";

import AdminOverview from "../pages/admin/OverviewPage";
import VolunteerOverview from "../pages/volunteer/OverviewPage";
import VeterinarianOverview from "../pages/veterinarian/OverviewPage";
import UserOverview from "../pages/user/OverviewPage";

import DogsPage from "../pages/dogs/DogsPages";
import AvailableTasksPage from "../pages/volunteer/AvailableTasksPage";
import MyAssignmentsPage from "../pages/volunteer/MyAssignmentsPage";
import AssignmentDetailsPage from "../pages/volunteer/AssignmentDetailsPage";
import { VolunteerDetailsPage } from "../pages/volunteer/VolunteersPages";

import ProfilePage from "../pages/profile/ProfilePage";
import RabiesAwarenessPage from "../pages/awareness/RabiesAwarenessPage";
import CreateReportPage, {
  UserReportsPage,
  UserReportDetailsPage,
} from "../pages/reports/CreateReportPage";
import ExploreDogs from "../components/app/dogs/ExploreDogs";
import DogDetail from "../components/app/dogs/DogDetail";
import UserVolunteersPage from "../pages/user/UserVolunteersPage";
import UserVeterinariansPage from "../pages/user/UserVeterinarianPages";
import AdminVolunteersPage from "../pages/admin/VolunteersPage";
import AdminVeterinariansPage from "../pages/admin/VeterinariansPage";
import AdminUsersPage, { AdminUserDetailsPage } from "../pages/admin/UsersPage";
import MedicalAssistanceRequestsPage from "../pages/admin/MedicalAssistanceRequestsPage";
import AdminAssignmentsPage from "../pages/admin/AssignmentsPage";
import AdminClinicsPage from "../pages/admin/ClinicsPage";
import AdminClinicRequestsPage from "../pages/admin/ClinicRequestsPage";
import { AdminDogCreationPage, VolunteerDogCreationPage } from "../pages/dogs/DogCreationPages";
import VeterinarianMedicalCarePage from "../pages/veterinarian/MedicalCarePage";
import MedicalRecordsPage from "../pages/veterinarian/MedicalRecordsPage";
import VaccinationsPage from "../pages/veterinarian/VaccinationsPage";
import VeterinarianAvailableTasksPage from "../pages/veterinarian/AvailableTasksPage";
import { ClinicDirectoryPage, ClinicRequestFormPage } from "../pages/clinics/ClinicPages";
import { useAuth } from "../hooks/useAuth";
import UserMedicalAssistancePage from "../pages/user/UserMedicalAssistancePage";

const appRoles = ["USER", "VOLUNTEER", "VETERINARIAN", "ADMIN"] as const;

function RabiesAwarenessLayout() {
  const { user } = useAuth();
  const role = appRoles.find((appRole) => appRole === user?.role) ?? "USER";

  return <AppLayout role={role} allowedRoles={[...appRoles]} />;
}

function AppRoutes() {
  return (
    <Routes>
      {/* Shared community resource */}
      <Route
        path="/rabies-awareness"
        element={
          <RabiesAwarenessLayout />
        }
      >
        <Route index element={<RabiesAwarenessPage />} />
      </Route>

      {/* ADMIN */}

      <Route path="/admin" element={<AppLayout role="ADMIN" />}>
        <Route index element={<AdminOverview />} />

        <Route path="dogs" element={<ExploreDogs />} />
        <Route path="dogs/create" element={<DogsPage />} />
        <Route path="dog-creation" element={<AdminDogCreationPage />} />
        <Route path="dogs/:id/edit" element={<DogDetail />} />
        <Route path="dogs/:id" element={<DogDetail />} />

        <Route path="reports" element={<UserReportsPage />} />
        <Route path="reports/create" element={<CreateReportPage />} />
        <Route path="reports/:id" element={<UserReportDetailsPage />} />
        <Route path="medical-assistance" element={<UserMedicalAssistancePage />} />

        <Route path="volunteers" element={<AdminVolunteersPage />} />
        <Route path="volunteers/:id" element={<VolunteerDetailsPage />} />
        <Route path="veterinarians" element={<AdminVeterinariansPage />} />
        <Route path="clinics" element={<AdminClinicsPage />} />
        <Route path="clinics/requests" element={<AdminClinicRequestsPage />} />
        <Route path="clinics/:id" element={<AdminClinicsPage />} />
        <Route path="clinic-requests" element={<Navigate to="/admin/clinics/requests" replace />} />
        <Route path="assignments" element={<AdminAssignmentsPage />} />
        <Route path="medical-assistance-requests" element={<MedicalAssistanceRequestsPage />} />
        <Route path="users" element={<AdminUsersPage />} />
        <Route path="users/:id" element={<AdminUserDetailsPage />} />

        <Route path="profile" element={<ProfilePage />} />
      </Route>

      {/* VOLUNTEER */}
      <Route path="/volunteer" element={<AppLayout role="VOLUNTEER" />}>
        <Route index element={<VolunteerOverview />} />

        <Route path="dogs" element={<DogsPage />} />
        <Route path="dog-creation" element={<VolunteerDogCreationPage />} />
        <Route path="dogs/:dog_id" element={<DogDetail />} />
        <Route path="tasks" element={<AvailableTasksPage />} />
        <Route path="tasks/:id" element={<AssignmentDetailsPage />} />
        <Route path="assignments" element={<MyAssignmentsPage />} />
        <Route path="assignments/:id" element={<AssignmentDetailsPage />} />
        <Route path="reports" element={<UserReportsPage />} />
        <Route path="reports/create" element={<CreateReportPage />} />
        <Route path="reports/:id" element={<UserReportDetailsPage />} />
        <Route path="clinics" element={<ClinicDirectoryPage />} />
        <Route path="clinics/:id" element={<ClinicDirectoryPage />} />
        <Route path="clinic-requests" element={<ClinicDirectoryPage />} />
        <Route path="clinic-requests/new" element={<ClinicRequestFormPage />} />
        <Route path="clinic-requests/:id/edit" element={<ClinicRequestFormPage />} />
        <Route path="clinic-requests/:id" element={<ClinicDirectoryPage />} />
        <Route path="rabies-awareness" element={<RabiesAwarenessPage />} />

        <Route path="profile" element={<ProfilePage />} />
      </Route>

      <Route path="/veterinarian" element={<AppLayout role="VETERINARIAN" />}>
        <Route index element={<VeterinarianOverview />} />
        <Route path="tasks" element={<VeterinarianAvailableTasksPage />} />
        <Route path="medical-care" element={<VeterinarianMedicalCarePage />} />
        <Route path="records" element={<MedicalRecordsPage />} />
        <Route path="vaccinations" element={<VaccinationsPage />} />
        <Route path="clinics" element={<ClinicDirectoryPage />} />
        <Route path="clinics/:id" element={<ClinicDirectoryPage />} />
        <Route path="clinic-requests" element={<ClinicDirectoryPage />} />
        <Route path="clinic-requests/new" element={<ClinicRequestFormPage />} />
        <Route path="clinic-requests/:id/edit" element={<ClinicRequestFormPage />} />
        <Route path="clinic-requests/:id" element={<ClinicDirectoryPage />} />
        <Route path="profile" element={<ProfilePage />} />
      </Route>

      <Route path="/user" element={<AppLayout role="USER" />}>
        <Route index element={<UserOverview />} />

        <Route path="reports" element={<UserReportsPage />} />
        <Route path="reports/create" element={<CreateReportPage />} />
        <Route path="reports/:id" element={<UserReportDetailsPage />} />

        <Route path="dogs" element={<ExploreDogs />} />
        <Route path="dogs/:dog_id" element={<DogDetail />} />
        <Route path="volunteers" element={<UserVolunteersPage />} />
        <Route path="veterinarians" element={<UserVeterinariansPage />} />
        <Route path="clinics" element={<ClinicDirectoryPage />} />
        <Route path="clinics/:id" element={<ClinicDirectoryPage />} />
        <Route path="clinic-requests" element={<ClinicDirectoryPage />} />
        <Route path="clinic-requests/new" element={<ClinicRequestFormPage />} />
        <Route path="clinic-requests/:id/edit" element={<ClinicRequestFormPage />} />
        <Route path="clinic-requests/:id" element={<ClinicDirectoryPage />} />

        <Route path="profile" element={<ProfilePage />} />
      </Route>
    </Routes>
  );
}

export default AppRoutes;
