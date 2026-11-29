import { useCallback, useEffect, useState } from "react";
import { useAuth } from "../../hooks/useAuth";
import { PageHeader, StatCard } from "../../components/app/shared/Shared";
import AvailableTasks from "../../components/app/volunteer/AvailableTasks";
import MyAssignments from "../../components/app/volunteer/MyAssignments";
import RecentActivity from "../../components/app/shared/RecentActivity";
import type { AssignmentActivity } from "../../components/app/shared/RecentActivity";
import api from "../../lib/api";

interface VolunteerStatistics {
  my_assignments: number;
  available_tasks: number;
  in_progress: number;
  completed: number;
}

const emptyStatistics: VolunteerStatistics = {
  my_assignments: 0,
  available_tasks: 0,
  in_progress: 0,
  completed: 0,
};

interface VolunteerAssignment {
  id: number;
  title: string;
  status: "accepted" | "in_progress";
}

interface AssignmentUpdate {
  id: number;
  assignment_id: number;
  updated_by: number;
  update_type: string;
  description: string;
  created_at: string;
}

const activityType = (type: string): AssignmentActivity["updateType"] => {
  switch (type) {
    case "progress":
      return "progress";
    case "issue":
      return "issue";
    case "location":
      return "location";
    default:
      return "note";
  }
};

export default function OverviewPage() {
  const { user } = useAuth();
  const [statistics, setStatistics] = useState(emptyStatistics);
  const [activities, setActivities] = useState<AssignmentActivity[]>([]);
  const [activityLoading, setActivityLoading] = useState(true);
  const [activityError, setActivityError] = useState(false);

  const fetchRecentUpdates = useCallback(async (isActive: () => boolean = () => true) => {
    setActivityLoading(true);
    setActivityError(false);

    try {
      const assignments = await Promise.all(
        (["accepted", "in_progress"] as const).map((status) =>
          api.get<VolunteerAssignment[]>("/assignments/assigned", {
            params: { status, page: 1, page_size: 100 },
          }),
        ),
      );
      const uniqueAssignments = Array.from(
        new Map(assignments.flatMap(({ data }) => data).map((assignment) => [assignment.id, assignment])).values(),
      );
      const updatesByAssignment = await Promise.all(
        uniqueAssignments.map(async (assignment) => {
          const { data } = await api.get<AssignmentUpdate[]>(
            `/assignments/${assignment.id}/updates`,
          );
          return data.map((update) => ({ update, assignment }));
        }),
      );

      if (!isActive()) return;
      const recent = updatesByAssignment
        .flat()
        .sort((a, b) => new Date(b.update.created_at).getTime() - new Date(a.update.created_at).getTime())
        .slice(0, 5)
        .map(({ update, assignment }) => ({
          id: update.id,
          updateType: activityType(update.update_type),
          description: update.description,
          assignmentTitle: assignment.title,
          updatedBy: update.updated_by === user?.id ? "You" : "Coordinator",
          createdAt: new Date(update.created_at).toLocaleString(undefined, {
            dateStyle: "medium",
            timeStyle: "short",
          }),
        }));
      setActivities(recent);
    } catch (error) {
      console.error("Failed to fetch volunteer assignment updates", error);
      if (isActive()) setActivityError(true);
    } finally {
      if (isActive()) setActivityLoading(false);
    }
  }, [user?.id]);

  useEffect(() => {
    if (!user) return;
    let active = true;
    void fetchRecentUpdates(() => active);
    return () => {
      active = false;
    };
  }, [fetchRecentUpdates, user]);

  useEffect(() => {
    if (!user) return;

    api
      .get<VolunteerStatistics>("/volunteers/statistics")
      .then(({ data }) => setStatistics(data))
      .catch((error) => console.error("Failed to fetch volunteer statistics", error));
  }, [user]);

  if (!user) return null;

  return (
    <>
      <PageHeader
        eyebrow="VOLUNTEER WORKSPACE"
        title={`Welcome back, ${user?.username ?? "Volunteer"}`}
        description="Your time and care make a difference. Here's your fieldwork overview."
        action={
          <a href="/volunteer/tasks" className="button-primary">
            Explore tasks →
          </a>
        }
      />

      <div className="stats-grid">
        <StatCard
          label="My assignments"
          value={String(statistics.my_assignments)}
          icon="📋"
          footnote="All assigned tasks"
        />

        <StatCard
          label="Available tasks"
          value={String(statistics.available_tasks)}
          icon="🐾"
          footnote="Ready to be claimed"
        />

        <StatCard
          label="In progress"
          value={String(statistics.in_progress)}
          icon="⏳"
          footnote="Currently working on"
        />

        <StatCard
          label="Completed"
          value={String(statistics.completed)}
          icon="✓"
          footnote="Your completed tasks"
        />
      </div>
      <div className="mt-6">
        <AvailableTasks />
      </div>
      <div className="mt-6">
        <MyAssignments />
      </div>

      <div className="mt-6">
        <RecentActivity
          activities={activities}
          title="My recent updates"
          subtitle="Latest updates on your assignments."
          loading={activityLoading}
          error={activityError}
          onRetry={() => void fetchRecentUpdates()}
        />
      </div>
    </>
  );
}
