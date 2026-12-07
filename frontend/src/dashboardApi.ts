type Topic =
  | "delivery"
  | "support"
  | "product"
  | "pending_review"
  | "unclassified";

type PeriodMetrics = {
  total: number;
  average_rating: number | null;
  topic_counts: Record<Topic, number>;
  topic_percentages: Record<Topic, number | null>;
};

export type DashboardComparison = {
  first: PeriodMetrics;
  second: PeriodMetrics;
  change_percentage_points: Record<Topic, number> | null;
};

type DashboardDates = {
  first_start: string;
  first_end: string;
  second_start: string;
  second_end: string;
};

export async function fetchDashboard(
  organizationId: number,
  token: string,
  dates: DashboardDates,
): Promise<DashboardComparison> {
  const params = new URLSearchParams({
    ...dates,
    model_version: "synthetic-v3",
  });

  const response = await fetch(
    `/organizations/${organizationId}/dashboard?${params}`,
    { headers: { Authorization: `Bearer ${token}` } },
  );

  if (!response.ok) {
    throw new Error(
      `No se pudo consultar el dashboard (HTTP ${response.status}).`,
    );
  }

  return response.json();
}
