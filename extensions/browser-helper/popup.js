document.getElementById("go")?.addEventListener("click", async () => {
  const q = document.getElementById("q")?.value || "";
  const out = document.getElementById("out");
  if (!out) return;
  out.textContent = "Querying local http://localhost:8060 ...";
  try {
    const res = await fetch(`http://localhost:8060/api/v1/schemes?limit=3&q=${encodeURIComponent(q)}`, {
      credentials: "omit", redirect: "error", signal: AbortSignal.timeout(10000)
    });
    if (!res.ok) {
      out.textContent = `Local search failed (HTTP ${res.status}).`;
      return;
    }
    const data = await res.json();
    out.textContent = (data.items || []).slice(0, 3).map((s) => `${s.short_name} (${s.verification_status})`).join("\n") || "No match";
  } catch (e) {
    out.textContent = "Start local JanSeva backend on :8060 first.";
  }
});
