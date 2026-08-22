import type {
  ActivityAnalysisResponse,
  AnalysisSummary,
  Recommendation,
  SkillGap,
} from "../types/analysis";
import type { Process } from "../types/process";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8080";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      Accept: "application/json",
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
  });

  if (!response.ok) {
    let detail = `Request failed (${response.status})`;

    try {
      const body = (await response.json()) as { detail?: string };
      if (body.detail) detail = body.detail;
    } catch {
      // Keep the HTTP status message.
    }

    throw new Error(detail);
  }

  return response.json() as Promise<T>;
}

function normalizeProcesses(data: unknown): Process[] {
  if (!Array.isArray(data)) return [];

  return data.map((item) => {
    const value = item as Record<string, unknown>;
    return {
      id: Number(value.id ?? value.process_id),
      name: String(value.name ?? value.process_name ?? "Unnamed process"),
      description:
        value.description == null ? null : String(value.description),
    };
  });
}

export async function getProcesses(): Promise<Process[]> {
  const data = await request<unknown>("/processes/");
  return normalizeProcesses(data);
}

export async function getProcessSummary(
  processId: number,
): Promise<AnalysisSummary> {
  return request<AnalysisSummary>(`/analysis/summary/${processId}`);
}

export async function getProcessActivities(
  processId: number,
): Promise<ActivityAnalysisResponse> {
  return request<ActivityAnalysisResponse>(`/analysis/process/${processId}`);
}

export async function getSkillGaps(processId: number): Promise<{
  process_id: number;
  process_name: string;
  skill_gaps: SkillGap[];
}> {
  return request(`/analysis/skill-gaps/${processId}`);
}

export async function getRecommendations(processId: number): Promise<{
  process_id: number;
  process_name: string;
  recommendations: Recommendation[];
}> {
  return request(`/analysis/recommendations/${processId}`);
}


export async function runProcessAnalysis(
  processId: number,
) {
  const response = await fetch(
    `${API_BASE_URL}/analysis/process/${processId}/run`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
    },
  );

  if (!response.ok) {
    const errorText =
      await response.text();

    throw new Error(
      errorText ||
        `Failed to run AI analysis (${response.status})`,
    );
  }

  return response.json();
}