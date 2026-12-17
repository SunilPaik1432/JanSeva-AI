"""Safe Semantic Response Cache strictly for public, source-grounded factual queries."""
import hashlib
import re
import threading
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class SemanticCacheEntry:
    cache_key: str
    normalized_query: str
    language: str
    source_version_hash: str
    prompt_version: str
    model_used: str
    answer: str
    citations: List[Dict[str, str]]
    workflow: str
    created_at: float
    hits: int = 0


class SemanticResponseCache:
    """In-memory TTL cache isolated strictly to non-private factual queries."""

    def __init__(self, max_entries: int = 250, ttl_seconds: int = 3600) -> None:
        self._lock = threading.Lock()
        self._entries: Dict[str, SemanticCacheEntry] = {}
        self._max_entries = max_entries
        self._ttl_seconds = ttl_seconds
        self.hit_count = 0
        self.miss_count = 0
        self.bypass_count = 0

    @staticmethod
    def _normalize_query(query: str) -> str:
        tokens = re.findall(r"[a-z0-9\u0900-\u097F]+", (query or "").lower())
        return " ".join(tokens)

    @staticmethod
    def build_key(query: str, language: str, source_version_hash: str, prompt_version: str) -> str:
        norm = SemanticResponseCache._normalize_query(query)
        raw = f"{norm}|{language}|{source_version_hash}|{prompt_version}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def is_cache_eligible(self, include_profile_context: bool, has_private_doc_context: bool = False) -> bool:
        return (not include_profile_context) and (not has_private_doc_context)

    def lookup(
        self,
        query: str,
        language: str,
        source_version_hash: str,
        prompt_version: str = "v3.0.0",
        include_profile_context: bool = True,
        has_private_doc_context: bool = False,
    ) -> Optional[Dict[str, Any]]:
        if not self.is_cache_eligible(include_profile_context, has_private_doc_context):
            with self._lock:
                self.bypass_count += 1
            return None

        key = self.build_key(query, language, source_version_hash, prompt_version)
        now = time.time()
        with self._lock:
            entry = self._entries.get(key)
            if not entry:
                self.miss_count += 1
                return None
            if now - entry.created_at > self._ttl_seconds:
                del self._entries[key]
                self.miss_count += 1
                return None
            entry.hits += 1
            self.hit_count += 1
            return {
                "answer": entry.answer,
                "citations": entry.citations,
                "workflow": entry.workflow,
                "model_used": f"cache:{entry.model_used}",
                "cache_hit": True,
            }

    def store(
        self,
        query: str,
        language: str,
        source_version_hash: str,
        prompt_version: str,
        model_used: str,
        answer: str,
        citations: List[Dict[str, str]],
        workflow: str,
        include_profile_context: bool = True,
        has_private_doc_context: bool = False,
    ) -> bool:
        if not self.is_cache_eligible(include_profile_context, has_private_doc_context):
            return False
        if not answer or not citations:
            return False

        key = self.build_key(query, language, source_version_hash, prompt_version)
        with self._lock:
            if len(self._entries) >= self._max_entries:
                oldest_key = min(self._entries.keys(), key=lambda k: self._entries[k].created_at)
                del self._entries[oldest_key]
            self._entries[key] = SemanticCacheEntry(
                cache_key=key,
                normalized_query=self._normalize_query(query),
                language=language,
                source_version_hash=source_version_hash,
                prompt_version=prompt_version,
                model_used=model_used,
                answer=answer,
                citations=citations,
                workflow=workflow,
                created_at=time.time(),
            )
            return True

    def invalidate_all(self) -> int:
        with self._lock:
            count = len(self._entries)
            self._entries.clear()
            return count

    def stats(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "entries": len(self._entries),
                "hits": self.hit_count,
                "misses": self.miss_count,
                "private_bypasses": self.bypass_count,
                "ttl_seconds": self._ttl_seconds,
            }


semantic_cache = SemanticResponseCache()
