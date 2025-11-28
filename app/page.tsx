// app/page.jsx
"use client";
import { useState } from "react";
import ResultCard from "../components/ResultCard";
import Loader from "../components/Loader";

export default function HomePage() {
  const [budget, setBudget] = useState("");
  const [need, setNeed] = useState("gaming");
  const [gamingDuration, setGamingDuration] = useState(1);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  async function handleSubmit(e) {
    e.preventDefault();
    setError(null);
    setResult(null);
    setLoading(true);

    try {
      const res = await fetch("/api/diagnose", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          budget: Number(budget),
          needs: need,
          gaming_duration: Number(gamingDuration),
        }),
      });
      if (!res.ok) {
        const text = await res.text();
        throw new Error(text || "API error");
      }
      const data = await res.json();
      setResult(data);
    } catch (err) {
      console.error(err);
      setError(err.message || "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{ padding: 24, fontFamily: "Inter, system-ui, sans-serif" }}>
      <h1>🧠 Sistem Pakar — Rekomendasi Spesifikasi HP</h1>

      <form onSubmit={handleSubmit} style={{ maxWidth: 720, marginTop: 20 }}>
        <label>Budget (Rp)</label><br />
        <input
          type="number"
          value={budget}
          onChange={(e) => setBudget(e.target.value)}
          placeholder="contoh: 3000000"
          required
          style={{ padding: 8, width: "100%", marginBottom: 12 }}
        />

        <label>Kebutuhan utama</label><br />
        <select value={need} onChange={(e) => setNeed(e.target.value)} style={{ padding: 8, width: "100%", marginBottom: 12 }}>
          <option value="gaming">Gaming</option>
          <option value="fotografi">Fotografi</option>
          <option value="videografi">Videografi</option>
          <option value="produktivitas">Produktivitas</option>
          <option value="harian">Penggunaan Harian</option>
        </select>

        {need === "gaming" && (
          <>
            <label>Durasi gaming (jam per sesi)</label><br />
            <input
              type="number"
              min="0"
              value={gamingDuration}
              onChange={(e) => setGamingDuration(e.target.value)}
              style={{ padding: 8, width: "100%", marginBottom: 12 }}
            />
          </>
        )}

        <button type="submit" style={{ padding: "10px 16px" }} disabled={loading}>
          {loading ? "Memproses..." : "Dapatkan Rekomendasi"}
        </button>
      </form>

      <div style={{ marginTop: 24 }}>
        {loading && <Loader />}
        {error && <div style={{ color: "red" }}>{error}</div>}
        {result && <ResultCard result={result} />}
      </div>
    </main>
  );
}
