
export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Health = {
  ok: boolean;
  message: string;
};

export async function checkBackendHealth(): Promise<Health> {
  try {
    const response = await fetch(`${API_BASE_URL}/health`, {
      cache: "no-store",
    });

    if (!response.ok) {
      return { ok: false, message: `HTTP ${response.status}` };
    }

    const data = await response.json();

    return {
      ok: true,
      message: `${data.service} is ${data.status}`,
    };
  } catch {
    return {
      ok: false,
      message:
        "The request failed. Is the backend running, and is CORS configured?",
    };
  }
}
