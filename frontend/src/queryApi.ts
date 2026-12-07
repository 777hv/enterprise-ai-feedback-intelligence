export type Citation = {
  feedback_id: number;
  external_id: string;
  submitted_on: string;
  channel: string;
  quote: string;
  source_url: string;
};

export type QueryResult = {
  question: string;
  insufficient_evidence: boolean;
  citations: Citation[];
};

export type FeedbackSource = {
  feedback_id: number;
  external_id: string;
  submitted_on: string;
  channel: string;
  rating: number | null;
  comment: string;
};

async function getJson<T>(url: string, token: string): Promise<T> {
  const response = await fetch(url, {
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!response.ok) {
    throw new Error(`No se pudo completar la consulta (HTTP ${response.status}).`);
  }

  return response.json();
}

export function fetchQuery(
  organizationId: number,
  token: string,
  question: string,
): Promise<QueryResult> {
  const params = new URLSearchParams({ question });
  return getJson(`/organizations/${organizationId}/query?${params}`, token);
}

// Built from numeric IDs, never from a URL in the response, so the token only goes to our API.
export function fetchSource(
  organizationId: number,
  feedbackId: number,
  token: string,
): Promise<FeedbackSource> {
  return getJson(`/organizations/${organizationId}/feedback/${feedbackId}`, token);
}
