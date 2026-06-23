const fmt = (n, d = 2) =>
  n == null || Number.isNaN(n) ? '–'
    : n.toLocaleString('de-DE', { minimumFractionDigits: d, maximumFractionDigits: d });

const signClass = (n) => (n == null ? '' : n > 0 ? 'pos' : n < 0 ? 'neg' : '');
const fmtSigned = (n, d = 2) => (n == null || Number.isNaN(n) ? '–' : `${n > 0 ? '+' : ''}${fmt(n, d)}`);

export default function PositionsTable({ positions, quotes }) {
  if (!positions.length) {
    return <div className="card"><h2>Positionen</h2><p className="muted">Noch keine Positionen.</p></div>;
  }

  // Nur offene Positionen (Stückzahl > 0) in der Tabelle anzeigen.
  const openPositions = positions.filter((p) => p.quantity > 0);

  if (!openPositions.length) {
    return <div className="card"><h2>Positionen</h2><p className="muted">Keine offenen Positionen.</p></div>;
  }

  // Kennzahlen je Position aus Einstand + Live-Kurs ableiten.
  const rows = openPositions.map((p) => {
    const q = quotes[p.security.id];
    const price = q?.available ? q.current : null;
    const value = price != null ? price * p.quantity : null;            // aktueller Wert
    const dayAbs = q?.change_abs != null ? q.change_abs * p.quantity : null; // Tag € (gesamt)
    const dayPct = q?.change_pct ?? null;                                // Tag %
    const devAbs = value != null ? value - p.invested : null;           // G/V seit Kauf €
    const devPct = value != null && p.invested ? (devAbs / p.invested) * 100 : null;
    const target = q?.analyst_target ?? null;
    const targetAbs = target != null && price != null ? target - price : null;     // Analyst € je Stück
    const targetPct = target != null && price ? (targetAbs / price) * 100 : null;  // Analyst %
    return { p, price, value, dayAbs, dayPct, devAbs, devPct, target, targetAbs, targetPct };
  });

  const sum = rows.reduce((a, r) => ({
    invested: a.invested + r.p.invested,
    value: a.value + (r.value ?? 0),
    day: a.day + (r.dayAbs ?? 0),
    dev: a.dev + (r.devAbs ?? 0),
  }), { invested: 0, value: 0, day: 0, dev: 0 });
  const sumDayPct = sum.invested ? (sum.day / sum.invested) * 100 : null;
  const sumDevPct = sum.invested ? (sum.dev / sum.invested) * 100 : null;
  const hasQuotes = Object.keys(quotes).length > 0;

  return (
    <div className="card">
      <h2>Positionen</h2>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>WKN</th><th>Name</th><th className="r">Stück</th>
              <th className="r">Ø-Einstand</th><th className="r">Kurs</th>
              <th className="r">Tag €</th><th className="r">Tag %</th>
              <th className="r">Wert</th><th className="r">Investiert</th>
              <th className="r">G/V €</th><th className="r">G/V %</th>
              <th className="r">Analyst</th><th className="r">Analyst %</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.p.security.id}>
                <td className="mono">{r.p.security.wkn}</td>
                <td>{r.p.security.name || r.p.security.ticker || '–'}</td>
                <td className="r mono">{fmt(r.p.quantity, 0)}</td>
                <td className="r mono">{fmt(r.p.avg_buy_price)}</td>
                <td className="r mono">{fmt(r.price)}</td>
                <td className={`r mono ${signClass(r.dayAbs)}`}>{fmtSigned(r.dayAbs)}</td>
                <td className={`r mono ${signClass(r.dayPct)}`}>{fmtSigned(r.dayPct)}</td>
                <td className="r mono">{fmt(r.value)}</td>
                <td className="r mono">{fmt(r.p.invested)}</td>
                <td className={`r mono ${signClass(r.devAbs)}`}>{fmtSigned(r.devAbs)}</td>
                <td className={`r mono ${signClass(r.devPct)}`}>{fmtSigned(r.devPct)}</td>
                <td className="r mono">{fmt(r.target)}</td>
                <td className={`r mono ${signClass(r.targetPct)}`}>{fmtSigned(r.targetPct)}</td>
              </tr>
            ))}
            <tr className="total">
              <td colSpan="3">Summe</td>
              <td></td><td></td>
              <td className={`r mono ${signClass(sum.day)}`}>{fmtSigned(sum.day)}</td>
              <td className={`r mono ${signClass(sumDayPct)}`}>{hasQuotes ? fmtSigned(sumDayPct) : ''}</td>
              <td className="r mono">{hasQuotes ? fmt(sum.value) : '–'}</td>
              <td className="r mono">{fmt(sum.invested)}</td>
              <td className={`r mono ${signClass(sum.dev)}`}>{fmtSigned(sum.dev)}</td>
              <td className={`r mono ${signClass(sumDevPct)}`}>{hasQuotes ? fmtSigned(sumDevPct) : ''}</td>
              <td></td><td></td>
            </tr>
          </tbody>
        </table>
      </div>
      <p className="muted small">
        Tageswerte auf Basis Vortagesschluss. „Analyst" = mittleres Kursziel (Yahoo Finance).
        Werte erscheinen nach „Kurse aktualisieren".
      </p>
    </div>
  );
}
