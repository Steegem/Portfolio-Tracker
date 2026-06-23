const fmt = (n, d = 2) =>
  n == null || Number.isNaN(n) ? '–'
    : n.toLocaleString('de-DE', { minimumFractionDigits: d, maximumFractionDigits: d });

const signClass = (n) => (n == null ? '' : n > 0 ? 'pos' : n < 0 ? 'neg' : '');
const fmtSigned = (n, d = 2) => (n == null || Number.isNaN(n) ? '–' : `${n > 0 ? '+' : ''}${fmt(n, d)}`);

export default function PortfolioSummary({ positions, quotes }) {
  if (!positions.length) return null;

  const hasQuotes = Object.keys(quotes).length > 0;

  const totalInvested = positions.reduce((s, p) => s + p.invested, 0);
  const totalRealizedGain = positions.reduce((s, p) => s + p.realized_gain, 0);
  const totalFees = positions.reduce((s, p) => s + p.total_fees, 0);
  const openPositions = positions.filter((p) => p.quantity > 0);

  let totalValue = null;
  let unrealizedGain = null;
  let unrealizedPct = null;
  let dayChange = null;

  if (hasQuotes) {
    totalValue = 0;
    dayChange = 0;
    openPositions.forEach((p) => {
      const q = quotes[p.security.id];
      if (q?.available && q.current != null) {
        totalValue += q.current * p.quantity;
        if (q.change_abs != null) dayChange += q.change_abs * p.quantity;
      }
    });
    unrealizedGain = totalValue - totalInvested;
    unrealizedPct = totalInvested ? (unrealizedGain / totalInvested) * 100 : null;
  }

  return (
    <div className="card summary-card">
      <h2>Depot-Übersicht</h2>
      <div className="summary-grid">
        <div className="summary-item">
          <span className="summary-label">Investiert</span>
          <span className="summary-value mono">{fmt(totalInvested)} €</span>
        </div>
        <div className="summary-item">
          <span className="summary-label">Aktueller Wert</span>
          <span className="summary-value mono">{totalValue != null ? `${fmt(totalValue)} €` : '–'}</span>
        </div>
        <div className="summary-item">
          <span className="summary-label">G/V (unrealisiert)</span>
          <span className={`summary-value mono ${signClass(unrealizedGain)}`}>
            {unrealizedGain != null ? `${fmtSigned(unrealizedGain)} € (${fmtSigned(unrealizedPct)}%)` : '–'}
          </span>
        </div>
        <div className="summary-item">
          <span className="summary-label">Tagesveränderung</span>
          <span className={`summary-value mono ${signClass(dayChange)}`}>
            {dayChange != null ? `${fmtSigned(dayChange)} €` : '–'}
          </span>
        </div>
        <div className="summary-item">
          <span className="summary-label">G/V (realisiert)</span>
          <span className={`summary-value mono ${signClass(totalRealizedGain)}`}>
            {fmtSigned(totalRealizedGain)} €
          </span>
        </div>
        <div className="summary-item">
          <span className="summary-label">Gebühren (gesamt)</span>
          <span className="summary-value mono muted">{fmt(totalFees)} €</span>
        </div>
        <div className="summary-item">
          <span className="summary-label">Positionen</span>
          <span className="summary-value mono">{openPositions.length} offen / {positions.length} gesamt</span>
        </div>
      </div>
    </div>
  );
}
