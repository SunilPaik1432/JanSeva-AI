"""Multi-Model Router with warm affinity, circuit breaker, concurrency control & latency tracking."""
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Deque, Dict, Optional
from app.core.config import get_settings

settings = get_settings()


@dataclass
class ModelCircuitStats:
    model_name: str
    role: str
    state: str = "CLOSED"  # CLOSED | OPEN | HALF_OPEN
    failure_count: int = 0
    consecutive_failures: int = 0
    success_count: int = 0
    last_failure_at: float = 0.0
    cooldown_seconds: int = 45
    latencies_ms: Deque[int] = field(default_factory=lambda: deque(maxlen=25))

    @property
    def avg_latency_ms(self) -> int:
        if not self.latencies_ms:
            return 0
        return int(sum(self.latencies_ms) / len(self.latencies_ms))


class MultiModelRouter:
    """Routes AI tasks to optimal local Ollama models without unnecessary model switching."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._semaphore = threading.BoundedSemaphore(2)
        self._warm_model: Optional[str] = settings.OLLAMA_CHAT_MODEL
        self._stats: Dict[str, ModelCircuitStats] = {
            settings.OLLAMA_CHAT_MODEL: ModelCircuitStats(
                model_name=settings.OLLAMA_CHAT_MODEL,
                role="fast_factual_and_structured",
            ),
            settings.OLLAMA_COMPLEX_MODEL: ModelCircuitStats(
                model_name=settings.OLLAMA_COMPLEX_MODEL,
                role="deep_reasoning_optional",
            ),
        }

    def _get_stats(self, model_name: str) -> ModelCircuitStats:
        if model_name not in self._stats:
            self._stats[model_name] = ModelCircuitStats(model_name=model_name, role="custom")
        return self._stats[model_name]

    def is_circuit_available(self, model_name: str) -> bool:
        with self._lock:
            st = self._get_stats(model_name)
            if st.state == "CLOSED":
                return True
            if st.state == "OPEN":
                if time.time() - st.last_failure_at >= st.cooldown_seconds:
                    st.state = "HALF_OPEN"
                    return True
                return False
            return True

    def select_model(
        self,
        workflow: str,
        complexity: str = "standard",
        explicit_model: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Select optimal model avoiding unnecessary CPU/RAM switching."""
        if explicit_model and self.is_circuit_available(explicit_model):
            return {
                "model": explicit_model,
                "reason": "explicit_request",
                "num_ctx": 3072,
                "max_tokens": 500,
                "timeout_seconds": 35 if explicit_model == settings.OLLAMA_COMPLEX_MODEL else 28,
            }

        # Deterministic workflows never require heavyweight reasoning model switching
        fast_model = settings.OLLAMA_CHAT_MODEL
        complex_model = settings.OLLAMA_COMPLEX_MODEL

        if complexity == "deep_compare" and self.is_circuit_available(complex_model):
            chosen = complex_model
            reason = "deep_reasoning_requested"
            timeout = 35
        elif self.is_circuit_available(fast_model):
            chosen = fast_model
            reason = "warm_fast_affinity" if self._warm_model == fast_model else "fast_default"
            timeout = 25
        elif self.is_circuit_available(complex_model):
            chosen = complex_model
            reason = "failover_secondary"
            timeout = 32
        else:
            chosen = fast_model
            reason = "circuit_recovery_probe"
            timeout = 18

        return {
            "model": chosen,
            "reason": reason,
            "num_ctx": 3072,
            "max_tokens": 420 if workflow != "deep_research" else 650,
            "timeout_seconds": timeout,
        }

    def record_success(self, model_name: str, latency_ms: int) -> None:
        with self._lock:
            st = self._get_stats(model_name)
            st.success_count += 1
            st.consecutive_failures = 0
            st.state = "CLOSED"
            st.latencies_ms.append(max(0, int(latency_ms)))
            self._warm_model = model_name

    def record_failure(self, model_name: str, latency_ms: int = 0) -> None:
        with self._lock:
            st = self._get_stats(model_name)
            st.failure_count += 1
            st.consecutive_failures += 1
            st.last_failure_at = time.time()
            if latency_ms:
                st.latencies_ms.append(int(latency_ms))
            if st.consecutive_failures >= 2:
                st.state = "OPEN"

    def acquire_slot(self, timeout: float = 5.0) -> bool:
        return self._semaphore.acquire(timeout=timeout)

    def release_slot(self) -> None:
        try:
            self._semaphore.release()
        except ValueError:
            pass

    def get_metrics(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "warm_model": self._warm_model,
                "models": {
                    name: {
                        "role": st.role,
                        "circuit_state": st.state,
                        "success_count": st.success_count,
                        "failure_count": st.failure_count,
                        "consecutive_failures": st.consecutive_failures,
                        "avg_latency_ms": st.avg_latency_ms,
                        "recent_latencies_ms": list(st.latencies_ms),
                    }
                    for name, st in self._stats.items()
                },
            }


model_router = MultiModelRouter()
