/**
 * Official lightweight TypeScript SDK for JanSeva AI v3.0.0.
 */
export interface JanSevaClientOptions {
  baseUrl?: string;
  token?: string;
}

export class JanSevaSDK {
  private baseUrl: string;
  private token?: string;

  constructor(options: JanSevaClientOptions = {}) {
    this.baseUrl = (options.baseUrl || "http://localhost:8060").replace(/\/$/, "");
    this.token = options.token;
  }

  setToken(token: string) {
    this.token = token;
  }

  private async request<T>(path: string, init: RequestInit = {}): Promise<T> {
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      ...(init.headers as Record<string, string> | undefined),
    };
    if (this.token) {
      headers.Authorization = `Bearer ${this.token}`;
    }
    const res = await fetch(`${this.baseUrl}${path}`, { ...init, headers });
    if (!res.ok) {
      throw new Error(`JanSeva API error (${res.status})`);
    }
    return res.json() as Promise<T>;
  }

  health() {
    return this.request<Record<string, unknown>>("/api/v1/health");
  }

  searchSchemes(q = "") {
    const qs = q ? `?q=${encodeURIComponent(q)}` : "";
    return this.request<Array<Record<string, unknown>>>(`/api/v1/schemes${qs}`);
  }

  listStatesDirectory() {
    return this.request<Record<string, unknown>>("/api/v1/states-directory");
  }

  getKnowledgeGraph(q = "") {
    return this.request<Record<string, unknown>>(`/api/v1/knowledge-graph?q=${encodeURIComponent(q)}`);
  }

  factCheck(claim: string) {
    return this.request<Record<string, unknown>>("/api/ai/fact-check", {
      method: "POST",
      body: JSON.stringify({ claim }),
    });
  }
}
