import { useState, useEffect } from "react";
import { useSearchParams } from "react-router-dom";
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  Legend, ResponsiveContainer,
} from "recharts";
import { getPortfolios, runSimulation, getSimulations } from "../services/api";
import "./Simulations.css";

function fmt(v) {
  return v >= 1_000_000
    ? `${(v / 1_000_000).toFixed(2)} M€`
    : `${Math.round(v).toLocaleString("fr-FR")} €`;
}

function buildChartData(sim) {
  const pts = [];
  const r = sim.annual_return_rate / 100;
  const rp = Math.max(r - 0.04, 0);
  const ro = r + 0.04;
  const mc = sim.monthly_contribution;
  for (let y = 0; y <= sim.horizon_years; y++) {
    const grow = (rate) => {
      const mr = rate / 12;
      const n = y * 12;
      if (mr === 0) return sim.initial_value + mc * n;
      return sim.initial_value * Math.pow(1 + mr, n) + mc * ((Math.pow(1 + mr, n) - 1) / mr);
    };
    pts.push({
      year: `An ${y}`,
      Pessimiste: Math.round(grow(rp)),
      Réaliste:   Math.round(grow(r)),
      Optimiste:  Math.round(grow(ro)),
    });
  }
  return pts;
}

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="chart-tooltip">
      <div className="tooltip-label">{label}</div>
      {payload.map(p => (
        <div key={p.name} className="tooltip-row">
          <span style={{ color: p.color }}>{p.name}</span>
          <span className="mono">{fmt(p.value)}</span>
        </div>
      ))}
    </div>
  );
};

export default function Simulations() {
  const [searchParams] = useSearchParams();
  const initPortfolioId = searchParams.get("portfolio");

  const [portfolios, setPortfolios] = useState([]);
  const [selectedId, setSelectedId] = useState(initPortfolioId || "");
  const [simulations, setSimulations] = useState([]);
  const [activeSim, setActiveSim] = useState(null);
  const [chartData, setChartData] = useState([]);
  const [form, setForm] = useState({ horizon_years: 10, monthly_contribution: 200 });
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    getPortfolios()
      .then((pf) => {
        setPortfolios(pf);
        const id = initPortfolioId || (pf[0]?.id?.toString() || "");
        setSelectedId(id);
        if (id) return getSimulations(id);
      })
      .then((sims) => {
        if (sims?.length) { setSimulations(sims); setActiveSim(sims[0]); setChartData(buildChartData(sims[0])); }
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const handlePortfolioChange = async (id) => {
    setSelectedId(id); setSimulations([]); setActiveSim(null); setChartData([]);
    if (!id) return;
    try {
      const sims = await getSimulations(id);
      if (sims.length) { setSimulations(sims); setActiveSim(sims[0]); setChartData(buildChartData(sims[0])); }
    } catch {}
  };

  const handleRun = async (e) => {
    e.preventDefault();
    if (!selectedId) return;
    setRunning(true); setError("");
    try {
      const sim = await runSimulation(selectedId, {
        horizon_years: parseInt(form.horizon_years),
        monthly_contribution: parseFloat(form.monthly_contribution),
      });
      const updated = [sim, ...simulations];
      setSimulations(updated);
      setActiveSim(sim);
      setChartData(buildChartData(sim));
    } catch (err) { setError(err.message); }
    finally { setRunning(false); }
  };

  if (loading) return <div className="loading-screen"><span className="spinner" /> Chargement…</div>;

  return (
    <div className="simulations-page">
      <div className="page-header">
        <h1>Simulations de rendement</h1>
        <p className="text-secondary">Projetez votre capital sur plusieurs scénarios</p>
      </div>

      <div className="sim-layout">
        {/* Controls */}
        <div className="sim-controls">
          <div className="card">
            <div className="section-title">Paramètres</div>
            {error && <div className="error-msg">{error}</div>}
            <form onSubmit={handleRun}>
              <div className="form-group">
                <label>Portefeuille</label>
                <select value={selectedId} onChange={e => handlePortfolioChange(e.target.value)}>
                  <option value="">— Choisir —</option>
                  {portfolios.map(p => <option key={p.id} value={p.id}>{p.name}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label>Horizon de simulation</label>
                <div className="slider-row">
                  <input
                    type="range" min={1} max={30}
                    value={form.horizon_years}
                    onChange={e => setForm({ ...form, horizon_years: e.target.value })}
                    className="slider"
                  />
                  <span className="slider-val mono">{form.horizon_years} ans</span>
                </div>
              </div>
              <div className="form-group">
                <label>Versement mensuel (€)</label>
                <input
                  type="number"
                  value={form.monthly_contribution}
                  onChange={e => setForm({ ...form, monthly_contribution: e.target.value })}
                  min={0}
                />
              </div>
              <button
                type="submit"
                className="btn btn-primary"
                style={{ width: "100%", justifyContent: "center" }}
                disabled={running || !selectedId}
              >
                {running ? <><span className="spinner" /> Simulation…</> : "◎ Lancer la simulation"}
              </button>
            </form>
          </div>

          {/* History */}
          {simulations.length > 0 && (
            <div className="card sim-history">
              <div className="section-title">Historique</div>
              {simulations.map(s => (
                <div
                  key={s.id}
                  className={`sim-hist-item ${activeSim?.id === s.id ? "active" : ""}`}
                  onClick={() => { setActiveSim(s); setChartData(buildChartData(s)); }}
                >
                  <div className="sim-hist-horizon">{s.horizon_years} ans</div>
                  <div className="sim-hist-val mono">{fmt(s.realistic_value)}</div>
                  <div className="sim-hist-date text-muted">{new Date(s.created_at).toLocaleDateString("fr-FR")}</div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Chart + results */}
        <div className="sim-main">
          {activeSim ? (
            <>
              {/* Scenario cards */}
              <div className="scenario-row">
                <div className="scenario-card pessimiste">
                  <div className="scenario-label">Pessimiste</div>
                  <div className="scenario-val mono">{fmt(activeSim.pessimistic_value)}</div>
                  <div className="scenario-rate text-muted mono">
                    {Math.max(activeSim.annual_return_rate - 4, 0).toFixed(1)}% / an
                  </div>
                </div>
                <div className="scenario-card realiste">
                  <div className="scenario-label">Réaliste</div>
                  <div className="scenario-val mono">{fmt(activeSim.realistic_value)}</div>
                  <div className="scenario-rate mono">{activeSim.annual_return_rate.toFixed(1)}% / an</div>
                </div>
                <div className="scenario-card optimiste">
                  <div className="scenario-label">Optimiste</div>
                  <div className="scenario-val mono">{fmt(activeSim.optimistic_value)}</div>
                  <div className="scenario-rate text-muted mono">
                    {(activeSim.annual_return_rate + 4).toFixed(1)}% / an
                  </div>
                </div>
              </div>

              {/* Chart */}
              <div className="card chart-card">
                <div className="chart-header">
                  <div className="section-title">Projection sur {activeSim.horizon_years} ans</div>
                  <div className="text-secondary" style={{ fontSize: "0.8rem" }}>
                    Capital initial : {fmt(activeSim.initial_value)} · Versement : {fmt(activeSim.monthly_contribution)}/mois
                  </div>
                </div>
                <ResponsiveContainer width="100%" height={320}>
                  <AreaChart data={chartData} margin={{ top: 10, right: 10, left: 10, bottom: 0 }}>
                    <defs>
                      <linearGradient id="gPess" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#ef4444" stopOpacity={0.15} />
                        <stop offset="95%" stopColor="#ef4444" stopOpacity={0} />
                      </linearGradient>
                      <linearGradient id="gReal" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.2} />
                        <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                      </linearGradient>
                      <linearGradient id="gOpti" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#10b981" stopOpacity={0.2} />
                        <stop offset="95%" stopColor="#10b981" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e2d42" />
                    <XAxis dataKey="year" tick={{ fill: "#4a5878", fontSize: 11 }} axisLine={false} tickLine={false} />
                    <YAxis tickFormatter={v => v >= 1e6 ? `${(v/1e6).toFixed(1)}M€` : `${Math.round(v/1000)}k€`}
                      tick={{ fill: "#4a5878", fontSize: 11 }} axisLine={false} tickLine={false} width={60} />
                    <Tooltip content={<CustomTooltip />} />
                    <Legend wrapperStyle={{ fontSize: "0.78rem", color: "#7a8ba8", paddingTop: 8 }} />
                    <Area type="monotone" dataKey="Pessimiste" stroke="#ef4444" fill="url(#gPess)" strokeWidth={1.5} dot={false} />
                    <Area type="monotone" dataKey="Réaliste"   stroke="#3b82f6" fill="url(#gReal)" strokeWidth={2}   dot={false} />
                    <Area type="monotone" dataKey="Optimiste"  stroke="#10b981" fill="url(#gOpti)" strokeWidth={1.5} dot={false} />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </>
          ) : (
            <div className="card empty-state" style={{ padding: "80px 24px", textAlign: "center" }}>
              <div className="empty-icon" style={{ fontSize: "3rem", marginBottom: 16 }}>◎</div>
              <h3>Lancez votre première simulation</h3>
              <p className="text-secondary" style={{ fontSize: "0.85rem", marginTop: 8 }}>
                Sélectionnez un portefeuille et configurez les paramètres à gauche.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
