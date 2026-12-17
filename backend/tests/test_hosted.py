import httpx
import pytest
from app.services import ai_providers
from app.agents.orchestrator import _infer


@pytest.fixture
def hosted(monkeypatch):
    settings = ai_providers.get_settings()
    for field, value in dict(AI_PROVIDER="openai_compatible", OLLAMA_ENABLED=False,
                             HOSTED_AI_BASE_URL="https://example.invalid/", HOSTED_AI_MODEL="gemini-test",
                             HOSTED_AI_API_KEY="synthetic").items():
        monkeypatch.setattr(settings, field, value)
    return {"system_prompt": "rules", "public_prompt": "public", "user_prompt": "private"}


def test_hosted_chat(client, hosted, monkeypatch):
    calls = []

    def post(self, url, **kwargs):
        if not str(url).startswith("https://example.invalid"):
            return original(self, url, **kwargs)
        calls.append(kwargs["json"])
        return httpx.Response(200, json={"model": "served-test", "choices": [{"message": {"content": "Hosted answer"}}]})

    original = httpx.Client.post
    monkeypatch.setattr(httpx.Client, "post", post)
    token = client.post("/api/auth/demo-login").json()["access_token"]
    for path in ("messages", "stream"):
        response = client.post("/api/chat/" + path, headers={"Authorization": "Bearer " + token},
                               json={"message": "Tell me about PM MUDRA Yojana", "allow_hosted": True,
                                     "page_context": "Documents" if path == "stream" else None})
        assert response.status_code == 200
        assert "Hosted answer" in response.text and "served-test" in response.text
    assert len(calls) == 2
    assert all(c["model"] == "gemini-test" and "num_ctx" not in c for c in calls)


def test_private_and_failures(hosted, monkeypatch):
    calls = []

    def post(*args, **kwargs):
        calls.append(kwargs["json"])
        if len(calls) == 1:
            return httpx.Response(429)
        raise httpx.ReadTimeout("private")

    monkeypatch.setattr(httpx.Client, "post", post)
    assert not _infer(hosted, "qa", False, False, False)["ok"]
    assert not _infer(hosted, "qa", False, True, True)["ok"]
    assert not calls
    assert "429" in _infer(hosted, "qa", False, True, False)["error"]
    assert _infer(hosted, "qa", False, True, False, stream=True)[0]["error"] == "timeout"
    assert "private" not in str(calls)
