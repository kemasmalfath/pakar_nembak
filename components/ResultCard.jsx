// components/ResultCard.jsx
export default function ResultCard({ result }) {
  if (!result) return null;
  return (
    <div style={{ border: "1px solid #e5e7eb", padding: 16, borderRadius: 8, maxWidth: 760 }}>
      <h2>Hasil Rekomendasi</h2>
      <ul>
        <li><strong>Kategori:</strong> {result.kategori}</li>
        <li><strong>Rekomendasi RAM:</strong> {result.rekomendasi.ram}</li>
        <li><strong>Rekomendasi Storage:</strong> {result.rekomendasi.storage}</li>
        <li><strong>Chipset disarankan:</strong> {result.rekomendasi.chipset.join(", ")}</li>
        <li><strong>Catatan:</strong> {result.catatan}</li>
        <li><strong>Skor Kandidat (sample):</strong>
          {result.candidates ? (
            <ol>
              {result.candidates.map((c, i) => (
                <li key={i}>
                  {c.model} — Rp {Number(c.price).toLocaleString()} — Skor: {c.score}
                </li>
              ))}
            </ol>
          ) : <span> (tidak ada data katalog)</span>}
        </li>
      </ul>
    </div>
  );
}
