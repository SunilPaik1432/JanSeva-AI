const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8060";

export function getApiBase(): string {
  return API_BASE;
}

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("janseva_token");
}

export function setStoredToken(token: string | null): void {
  if (typeof window === "undefined") return;
  if (token) {
    localStorage.setItem("janseva_token", token);
  } else {
    localStorage.removeItem("janseva_token");
  }
}

export async function apiFetch<T = any>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers || {});
  if (!headers.has("Content-Type") && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
    credentials: "include",
  });

  if (!res.ok) {
    let errDetail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (body?.detail) {
        errDetail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
      }
    } catch {
      // ignore json parse error
    }
    const err = new Error(errDetail) as Error & { status?: number };
    err.status = res.status;
    throw err;
  }

  if (res.status === 204) return {} as T;
  return res.json();
}
