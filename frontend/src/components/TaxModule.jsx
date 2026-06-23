import { useCallback, useEffect, useState } from 'react';
import { api } from '../api';

const fmt = (n, d = 2) =>
  n == null || Number.isNaN(n) ? '–'
    : n.toLocaleString('de-DE', { minimumFractionDigits: d, maximumFractionDigits: d });

const signClass = (n) => (n == null ? '' : n > 0 ? 'pos' : n < 0 ? 'neg' : '');
const fmtSigned = (n, d = 2) => (n == null || Number.isNaN(n) ? '–' : `${n > 0 ? '+' : ''}${fmt(n, d)}`);

const DEFAULT_SETTINGS = {
  tax_year: 2026,
  kirchensteuer_enabled: false,
  kirchensteuer_rate: 0.09,
  pauschbetrag: 1000,
  pauschbetrag_used: 0,
};

export default function TaxModule({ positions, quotes }) {
  const [settings, setSettings] = useState(DEFAULT_SETTINGS);
  const [overview, setOverview] = useState(null);
  const [dirty, setDirty] = useState(false);
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState(null);

  const loadData = useCallback(async () => {
    try {
      const [s, o] = await Promise.all([api.getTaxSettings(), api.getTaxOverview()]);
      setSettings(s);
      setOverview(o);
    } catch (err) {
      setMsg(`Steuermodul laden fehlgeschlagen: ${err.message}`);
    }
  }, []);

  useEffect(() => { loadData(); }, [loadData]);

  const set = (k) => (e) => {
    const val = e.target.type === 'checkbox' ? e.target.checked
      : e.target.type === 'number' ? parseFloat(e.target.value) || 0
      : e.target.value;
    setSettings((s) => ({ ...s, [k]: val }));
    setDirty(true);
  };

  const save = async () => {
    setSaving(true);
    setMsg(null);
    try {
      const { id, ...payload } = settings;
      const updated = await api.updateTaxSettings(payload);
      setSettings(updated);
      const o = await api.getTaxOverview();
      setOverview(o);
      setDirty(false);
      setMsg('Einstellungen gespeichert.');
    } catch (err) {
      setMsg(`Fehler: ${err.message}`);
    } finally {
      setSaving(false);
    }
  };

  // --- Tax-Loss-Harvesting: lokal aus Positionen + Quotes berechnen ---
  const taxRate = overview?.tax_rate ?? 0.26375;
  const tlhSuggestions = [];

  if (Object.keys(quotes).length > 0) {
    positions.forEach((p) => {
      if (p.quantity <= 0) return;
      const q = quotes[p.security.id];
      if (!q?.available || q.current == null) return;

      const unrealizedGain = (q.current - p.avg_buy_price) * p.quantity;
      if (unrealizedGain >= 0) return; // kein Verlust

      const loss = Math.abs(unrealizedGain);
      const taxSaving = loss * taxRate;
      const estimatedCosts = 20; // ca. Transaktionskosten (Verkauf + Rückkauf)
      const netBenefit = taxSaving - estimatedCosts;

      if (netBenefit > 5) { // nur wenn Nettovorteil > 5€
        tlhSuggestions.push({
          security: p.security,
          quantity: p.quantity,
          avgBuy: p.avg_buy_price,
          currentPrice: q.current,
          unrealizedLoss: -loss,
          taxSaving: taxSaving,
          estimatedCosts,
          netBenefit,
        });
      }
    });
    tlhSuggestions.sort((a, b) => a.unrealizedLoss - b.unrealizedLoss); // groesster Verlust zuerst
  }

  return (
    <div className="card tax-module">
      <h2>Steueroptimierung</h2>

      {msg && <div className="tax-msg" onClick={() => setMsg(null)}>{msg}</div>}

      <div className="tax-layout">
        {/* --- Einstellungen --- */}
        <div className="tax-section">
          <h3>Einstellungen</h3>
          <div className="tax-form">
            <label>
              Steuerjahr
              <input type="number" value={settings.tax_year} onChange={set('tax_year')} min="2020" max="2099" />
            </label>
            <label className="tax-checkbox">
              <input type="checkbox" checked={settings.kirchensteuer_enabled} onChange={set('kirchensteuer_enabled')} />
              Kirchensteuer
            </label>
            {settings.kirchensteuer_enabled && (
              <label>
                KiSt-Satz
                <select value={settings.kirchensteuer_rate} onChange={set('kirchensteuer_rate')}>
                  <option value={0.08}>8% (BW, BY)</option>
                  <option value={0.09}>9% (übrige)</option>
                </select>
              </label>
            )}
            <label>
              Sparer-Pauschbetrag (€)
              <input type="number" step="1" min="0" value={settings.pauschbetrag} onChange={set('pauschbetrag')} />
            </label>
            <label>
              Davon genutzt (€)
              <input type="number" step="0.01" min="0" value={settings.pauschbetrag_used} onChange={set('pauschbetrag_used')} />
            </label>
            <button className="btn primary" onClick={save} disabled={!dirty || saving}>
              {saving ? 'Speichere…' : 'Speichern'}
            </button>
          </div>
        </div>

        {/* --- Übersicht --- */}
        {overview && (
          <div className="tax-section">
            <h3>Übersicht {overview.tax_year}</h3>
            <table className="tax-summary-table">
              <tbody>
                <tr>
                  <td>Realisierte Gewinne</td>
                  <td className={`r mono ${signClass(overview.realized_gains)}`}>{fmtSigned(overview.realized_gains)} €</td>
                </tr>
                <tr>
                  <td>Realisierte Verluste</td>
                  <td className="r mono neg">{overview.realized_losses > 0 ? `−${fmt(overview.realized_losses)}` : fmt(0)} €</td>
                </tr>
                <tr className="tax-sep">
                  <td>Netto</td>
                  <td className={`r mono ${signClass(overview.realized_net)}`}>{fmtSigned(overview.realized_net)} €</td>
                </tr>
                <tr>
                  <td>Sparer-Pauschbetrag</td>
                  <td className="r mono">{fmt(overview.pauschbetrag)} €</td>
                </tr>
                <tr>
                  <td>Davon verfügbar</td>
                  <td className="r mono">{fmt(overview.pauschbetrag_available)} €</td>
                </tr>
                <tr className="tax-sep">
                  <td>Steuerpflichtiger Betrag</td>
                  <td className="r mono">{fmt(overview.taxable_amount)} €</td>
                </tr>
                <tr>
                  <td>Steuersatz</td>
                  <td className="r mono small">{overview.tax_rate_label}</td>
                </tr>
                <tr className="tax-highlight">
                  <td>Geschätzte Steuer</td>
                  <td className="r mono">{fmt(overview.estimated_tax)} €</td>
                </tr>
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* --- Tax-Loss-Harvesting --- */}
      <div className="tax-section tlh-section">
        <h3>Tax-Loss-Harvesting Vorschläge</h3>
        {Object.keys(quotes).length === 0 ? (
          <p className="muted small">Erst „Kurse aktualisieren", um Vorschläge zu berechnen.</p>
        ) : tlhSuggestions.length === 0 ? (
          <p className="muted small">Keine Positionen mit relevantem Verlust gefunden.</p>
        ) : (
          <>
            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    <th>WKN</th>
                    <th>Name</th>
                    <th className="r">Stück</th>
                    <th className="r">Ø-Einstand</th>
                    <th className="r">Kurs</th>
                    <th className="r">Unreal. Verlust</th>
                    <th className="r">Steuerersparnis</th>
                    <th className="r">Kosten (ca.)</th>
                    <th className="r">Nettovorteil</th>
                  </tr>
                </thead>
                <tbody>
                  {tlhSuggestions.map((s) => (
                    <tr key={s.security.id}>
                      <td className="mono">{s.security.wkn}</td>
                      <td>{s.security.name || s.security.ticker || '–'}</td>
                      <td className="r mono">{fmt(s.quantity, 0)}</td>
                      <td className="r mono">{fmt(s.avgBuy)}</td>
                      <td className="r mono">{fmt(s.currentPrice)}</td>
                      <td className="r mono neg">{fmtSigned(s.unrealizedLoss)}</td>
                      <td className="r mono pos">{fmtSigned(s.taxSaving)}</td>
                      <td className="r mono muted">~{fmt(s.estimatedCosts)}</td>
                      <td className={`r mono ${signClass(s.netBenefit)}`}>{fmtSigned(s.netBenefit)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="muted small tlh-hint">
              Idee: Verlustposition verkaufen und ggf. sofort zurückkaufen, um den realisierten Verlust
              mit Gewinnen zu verrechnen. Transaktionskosten geschätzt (je ~10 € für Verkauf + Rückkauf).
            </p>
          </>
        )}
        <p className="tax-disclaimer">
          ⚠ Dies ist eine Entscheidungshilfe, keine Steuerberatung. Bitte vor Umsetzung steuerlichen Rat einholen.
        </p>
      </div>
    </div>
  );
}
