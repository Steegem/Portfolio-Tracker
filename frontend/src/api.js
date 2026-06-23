// Zentrale API-Anbindung an das FastAPI-Backend.
const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    let detail = res.statusText;
    try { detail = (await res.json()).detail || detail; } catch { /* ignore */ }
    throw new Error(detail);
  }
  return res.status === 204 ? null : res.json();
}

export const api = {
  // Transaktionen
  listTransactions: () => request('/transactions'),
  createTransaction: (data) => request('/transactions', { method: 'POST', body: JSON.stringify(data) }),
  deleteTransaction: (id) => request(`/transactions/${id}`, { method: 'DELETE' }),

  // Positionen & Wertpapiere
  listPositions: () => request('/positions'),
  listQuotes: () => request('/quotes'),

  // Steuermodul (v0.4)
  getTaxSettings: () => request('/tax/settings'),
  updateTaxSettings: (data) => request('/tax/settings', { method: 'PUT', body: JSON.stringify(data) }),
  getTaxOverview: () => request('/tax/overview'),
};
