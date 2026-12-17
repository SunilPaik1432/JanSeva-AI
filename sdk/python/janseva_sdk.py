"""Official lightweight Python SDK for JanSeva AI public & authenticated APIs."""
from typing import Any, Dict, List, Optional
import httpx


class JanSevaClient:
    """Zero-cost local/self-hosted client for JanSeva AI v3.0.0."""

    def __init__(self, base_url: str = "http://localhost:8060", token: Optional[str] = None, timeout: float = 20.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout

    def _headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def health(self) -> Dict[str, Any]:
        with httpx.Client(timeout=self.timeout) as c:
            r = c.get(f"{self.base_url}/api/v1/health")
            r.raise_for_status()
            return r.json()

    def search_schemes(self, query: str = "", jurisdiction: Optional[str] = None) -> List[Dict[str, Any]]:
        params: Dict[str, Any] = {}
        if query:
            params["q"] = query
        if jurisdiction:
            params["jurisdiction"] = jurisdiction
        with httpx.Client(timeout=self.timeout) as c:
            r = c.get(f"{self.base_url}/api/v1/schemes", params=params)
            r.raise_for_status()
            return r.json()

    def list_citizen_services(self) -> List[Dict[str, Any]]:
        with httpx.Client(timeout=self.timeout) as c:
            r = c.get(f"{self.base_url}/api/v1/citizen-services")
            r.raise_for_status()
            return r.json()

    def states_directory(self) -> Dict[str, Any]:
        with httpx.Client(timeout=self.timeout) as c:
            r = c.get(f"{self.base_url}/api/v1/states-directory")
            r.raise_for_status()
            return r.json()

    def knowledge_graph(self, query: str = "") -> Dict[str, Any]:
        with httpx.Client(timeout=self.timeout) as c:
            r = c.get(f"{self.base_url}/api/v1/knowledge-graph", params={"q": query})
            r.raise_for_status()
            return r.json()

    def demo_login(self) -> Dict[str, Any]:
        with httpx.Client(timeout=self.timeout) as c:
            r = c.post(f"{self.base_url}/api/auth/demo-login")
            r.raise_for_status()
            data = r.json()
            self.token = data.get("access_token")
            return data

    def fact_check(self, claim: str) -> Dict[str, Any]:
        with httpx.Client(timeout=self.timeout) as c:
            r = c.post(f"{self.base_url}/api/ai/fact-check", headers=self._headers(), json={"claim": claim})
            r.raise_for_status()
            return r.json()
