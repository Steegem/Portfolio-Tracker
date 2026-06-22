import { useState } from 'react';

const EMPTY = {
  wkn: '', isin: '', ticker: '', name: '',
  side: 'buy', quantity: '', price: '', fees: '0',
  trade_date: new Date().toISOString().slice(0, 10),
};

export default function TransactionForm({ onCreated, onError }) {
  const [form, setForm] = useState(EMPTY);
  const [busy, setBusy] = useState(false);

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  const submit = async (e) => {
    e.preventDefault();
    if (!form.wkn.trim()) return onError?.('WKN ist erforderlich.');
    if (!(parseFloat(form.quantity) > 0)) return onError?.('Stückzahl muss größer 0 sein.');
    if (!(parseFloat(form.price) >= 0)) return onError?.('Kurs ist ungültig.');
    setBusy(true);
    try {
      await onCreated({
        wkn: form.wkn.trim(),
        isin: form.isin.trim() || null,
        ticker: form.ticker.trim() || null,
        name: form.name.trim() || null,
        type: 'stock',
        currency: 'EUR',
        side: form.side,
        quantity: parseFloat(form.quantity),
        price: parseFloat(form.price),
        fees: parseFloat(form.fees) || 0,
        trade_date: form.trade_date,
      });
      setForm((f) => ({ ...EMPTY, trade_date: f.trade_date }));
    } catch (err) {
      onError?.(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="card" onSubmit={submit}>
      <h2>Transaktion erfassen</h2>
      <div className="grid">
        <label>WKN<input value={form.wkn} onChange={set('wkn')} placeholder="z. B. 716460" /></label>
        <label>ISIN<input value={form.isin} onChange={set('isin')} placeholder="z. B. DE0007164600" /></label>
        <label>Ticker<input value={form.ticker} onChange={set('ticker')} placeholder="z. B. SAP.DE" /></label>
        <label>Name<input value={form.name} onChange={set('name')} placeholder="z. B. SAP SE" /></label>
        <label>Art
          <select value={form.side} onChange={set('side')}>
            <option value="buy">Kauf</option>
            <option value="sell">Verkauf</option>
          </select>
        </label>
        <label>Stückzahl<input type="number" step="any" min="0" value={form.quantity} onChange={set('quantity')} /></label>
        <label>Kurs (€)<input type="number" step="any" min="0" value={form.price} onChange={set('price')} /></label>
        <label>Gebühren (€)<input type="number" step="any" min="0" value={form.fees} onChange={set('fees')} /></label>
        <label>Datum<input type="date" value={form.trade_date} onChange={set('trade_date')} /></label>
      </div>
      <button className="btn primary" type="submit" disabled={busy}>
        {busy ? 'Speichere…' : 'Hinzufügen'}
      </button>
    </form>
  );
}
