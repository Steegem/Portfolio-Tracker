import { useCallback, useEffect, useState } from 'react';
import { api } from './api';
import TransactionForm from './components/TransactionForm';
import TransactionsList from './components/TransactionsList';
import PositionsTable from './components/PositionsTable';

export default function App() {
  const [positions, setPositions] = useState([]);
  const [transactions, setTransactions] = useState([]);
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
        <h1>Portfolio-Tracker <span className="ver">v0.1</span></h1>
        <button className="btn ghost" onClick={reload}>Neu laden</button>
      </header>

      {msg && <div className={`banner ${msg.kind}`} onClick={() => setMsg(null)}>{msg.text}</div>}

      <main className="layout">
        <section className="col">
          <TransactionForm onCreated={createTransaction} onError={(t) => setMsg({ kind: 'error', text: t })} />
          <TransactionsList transactions={transactions} onDelete={deleteTransaction} />
        </section>
        <section className="col">
          <PositionsTable positions={positions} />
        </section>
      </main>
    </div>
  );
}
