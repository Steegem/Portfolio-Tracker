const fmt = (n, d = 2) =>
  n == null ? '–' : n.toLocaleString('de-DE', { minimumFractionDigits: d, maximumFractionDigits: d });

export default function TransactionsList({ transactions, onDelete }) {
  if (!transactions.length) {
    return <div className="card"><h2>Transaktionen</h2><p className="muted">Noch keine Transaktionen.</p></div>;
  }
  return (
    <div className="card">
      <h2>Transaktionen</h2>
      <table>
        <thead>
          <tr>
            <th>Datum</th><th>Art</th><th>WKN</th>
            <th className="r">Stück</th><th className="r">Kurs €</th><th className="r">Gebühren €</th><th></th>
          </tr>
        </thead>
        <tbody>
          {transactions.map((t) => (
            <tr key={t.id}>
              <td className="mono">{t.trade_date}</td>
              <td><span className={`tag ${t.side}`}>{t.side === 'buy' ? 'Kauf' : 'Verkauf'}</span></td>
              <td className="mono">{t.security.wkn}</td>
              <td className="r mono">{fmt(t.quantity, 0)}</td>
              <td className="r mono">{fmt(t.price)}</td>
              <td className="r mono">{fmt(t.fees)}</td>
              <td className="r"><button className="btn ghost small" onClick={() => onDelete(t.id)}>×</button></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
