const fmt = (n, d = 2) =>
  n == null ? '–' : n.toLocaleString('de-DE', { minimumFractionDigits: d, maximumFractionDigits: d });

export default function PositionsTable({ positions }) {
  if (!positions.length) {
    return <div className="card"><h2>Positionen</h2><p className="muted">Noch keine Positionen.</p></div>;
  }
  const totalInvested = positions.reduce((a, p) => a + p.invested, 0);

  return (
    <div className="card">
      <h2>Positionen</h2>
      <table>
        <thead>
          <tr>
            <th>WKN</th><th>Name</th><th className="r">Stück</th>
            <th className="r">Ø-Einstand €</th><th className="r">Investiert €</th>
          </tr>
        </thead>
        <tbody>
          {positions.map((p) => (
            <tr key={p.security.id}>
              <td className="mono">{p.security.wkn}</td>
              <td>{p.security.name || p.security.ticker || '–'}</td>
              <td className="r mono">{fmt(p.quantity, 0)}</td>
              <td className="r mono">{fmt(p.avg_buy_price)}</td>
              <td className="r mono">{fmt(p.invested)}</td>
            </tr>
          ))}
          <tr className="total">
            <td colSpan="4">Investiert gesamt</td>
            <td className="r mono">{fmt(totalInvested)}</td>
          </tr>
        </tbody>
      </table>
      <p className="muted small">Aktueller Kurs, Tagesveränderung und Analystenziel folgen in v0.2.</p>
    </div>
  );
}
