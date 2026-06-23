import { useCallback, useEffect, useState } from 'react';
import { api } from './api';
import TransactionForm from './components/TransactionForm';
import TransactionsList from './components/TransactionsList';
import PositionsTable from './components/PositionsTable';
import PortfolioSummary from './components/PortfolioSummary';
import TaxModule from './components/TaxModule';

export default function App() {
  const [positions, setPositions] = useState([]);
  const [transactions, setTransactions] = useState([]);
  const [quotes, setQuotes] = useState({});       // security_id -> quote
  const [quotesAt, setQuotesAt] = useState(null);  // Zeitstempel letzter Abruf
  const [loadingQuotes, setLoadingQuotes] = useState(false);
  const [msg, setMsg] = useState(null);

  const reload = useCallback(async () => {
    try {
      const [pos, txs] = await Promise.all([api.listPositions(), api.listTransactions()]);
      setPositions(pos);
      setTransactions(txs);
    } catch (err) {
      setMsg({ kind: 'error', text: `Backend nicht erreichbar: ${err.message}` });
    }
  }, []);

  useEffect(() => { reload(); }, [reload]);

  const refreshQuotes = async () => {
    setLoadingQuotes(true);
    try {
      const list = await api.listQuotes();
      const map = {};
      list.forEach((q) => { map[q.security_id] = q; });
      setQuotes(map);
      setQuotesAt(new Date());
      const missing = list.filter((q) => !q.available).length;
      setMsg(missing
        ? { kind: 'info', text: `Kurse aktualisiert. ${missing} Position(en) ohne Marktdaten (Ticker prüfen).` }
        : { kind: 'info', text: 'Kurse aktualisiert.' });
    } catch (err) {
      setMsg({ kind: 'error', text: `Kursabruf fehlgeschlagen: ${err.message}` });
    } finally {
      setLoadingQuotes(false);
    }
  };

  const createTransaction = async (data) => {
    await api.createTransaction(data);
    setMsg({ kind: 'info', text: 'Transaktion gespeichert.' });
    await reload();
  };

  const deleteTransaction = async (id) => {
    try {
      await api.deleteTransaction(id);
      await reload();
    } catch (err) {
      setMsg({ kind: 'error', text: err.message });
    }
  };

  return (
    <div className="app">
      <header className="topbar">
        <h1>Portfolio-Tracker <span className="ver">v0.4</span></h1>
        <div className="topbar-actions">
          {quotesAt && <span className="muted small">Stand: {quotesAt.toLocaleTimeString('de-DE')}</span>}
          <button className="btn primary" onClick={refreshQuotes} disabled={loadingQuotes}>
            {loadingQuotes ? 'Lade Kurse…' : 'Kurse aktualisieren'}
          </button>
          <button className="btn ghost" onClick={reload}>Neu laden</button>
        </div>
      </header>

      {msg && <div className={`banner ${msg.kind}`} onClick={() => setMsg(null)}>{msg.text}</div>}

      <main>
        <PortfolioSummary positions={positions} quotes={quotes} />
        <PositionsTable positions={positions} quotes={quotes} />
        <TaxModule positions={positions} quotes={quotes} />
        <div className="layout">
          <TransactionForm onCreated={createTransaction} onError={(t) => setMsg({ kind: 'error', text: t })} />
          <TransactionsList transactions={transactions} onDelete={deleteTransaction} />
        </div>
      </main>
    </div>
  );
}
