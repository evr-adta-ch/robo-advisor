import { useState, useEffect } from "react";
import { getPortfolios, createPortfolio, deletePortfolio, getProfile } from "../services/api";
import { Link } from "react-router-dom";
import "./Portfolios.css";

const ASSET_COLORS = {
  actions:"#3b82f6", obligations:"#10b981", immobilier:"#f59e0b",
  matieres_premieres:"#8b5cf6", cash:"#6b7280", crypto:"#ef4444",
};
const ASSET_LABELS = {
  actions:"Actions", obligations:"Obligations", immobilier:"Immobilier",
  matieres_premieres:"Matières premières", cash:"Liquidités", crypto:"Crypto",
};

export default function Portfolios() {
  const [portfolios, setPortfolios] = useState([]);
  const [profile, setProfile] = useState(null);
  const [selected, setSelected] = useState(null);
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(true);
  const [creating, setCreating] = useState(false);
  const [error, setError] = useState("");
  const [showForm, setShowForm] = useState(false);

  useEffect(() => {
    Promise.all([getPortfolios(), getProfile().catch(() => null)])
      .then(([pf, p]) => { setPortfolios(pf); setProfile(p); if (pf.length > 0) setSelected(pf[0]); })
      .finally(() => setLoading(false));
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    if (!name.trim()) return;
    setCreating(true); setError("");
    try {
      const p = await createPortfolio({ name });
      setPortfolios([...portfolios, p]);
      setSelected(p);
      setName(""); setShowForm(false);
    } catch (err) { setError(err.message); }
    finally { setCreating(false); }
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Archiver ce portefeuille ?")) return;
    await deletePortfolio(id);
    const updated = portfolios.filter(p => p.id !== id);
    setPortfolios(updated);
    setSelected(updated[0] || null);
  };

  if (loading) return <div className="loading-screen"><span className="spinner" /> Chargement…</div>;

  return (
    <div className="portfolios-page">
      <div className="page-header" style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
        <div>
          <h1>Portefeuilles</h1>
          <p className="text-secondary">Gérez vos allocations d'actifs</p>
        </div>
        {profile ? (
          <button className="btn btn-primary" onClick={() => setShowForm(!showForm)}>
            {showForm ? "Annuler" : "+ Nouveau portefeuille"}
          </button>
        ) : (
          <Link to="/profile" className="btn btn-ghost">Définir mon profil d'abord</Link>
        )}
      </div>

      {showForm && (
        <div className="card" style={{ marginBottom: 20, maxWidth: 480 }}>
          {error && <div className="error-msg">{error}</div>}
          <form onSubmit={handleCreate} style={{ display: "flex", gap: 12 }}>
            <div style={{ flex: 1 }}>
              <label>Nom du portefeuille</label>
              <input value={name} onChange={e => setName(e.target.value)} placeholder="Ex: Retraite 2045" required />
            </div>
            <button
              type="submit"
              className="btn btn-primary"
              style={{ alignSelf: "flex-end", whiteSpace: "nowrap" }}
              disabled={creating}
            >
              {creating ? <span className="spinner" /> : "Créer"}
            </button>
          </form>
        </div>
      )}

      {portfolios.length === 0 ? (
        <div className="card empty-state" style={{ padding: "60px 24px" }}>
          <div className="empty-icon">◉</div>
          <p style={{ fontSize: "0.95rem", marginBottom: 8 }}>Aucun portefeuille</p>
          <p className="text-secondary" style={{ fontSize: "0.82rem" }}>
            {profile ? "Créez votre premier portefeuille ci-dessus." : "Complétez d'abord votre profil de risque."}
          </p>
        </div>
      ) : (
        <div className="portfolios-layout">
          {/* List */}
          <div className="portfolio-list-panel">
            {portfolios.map(p => (
              <div
                key={p.id}
                className={`pf-list-item ${selected?.id === p.id ? "active" : ""}`}
                onClick={() => setSelected(p)}
              >
                <div className="pf-list-icon">◉</div>
                <div className="pf-list-info">
                  <div className="pf-list-name">{p.name}</div>
                  <div className="pf-list-val mono">
                    {p.total_value.toLocaleString("fr-FR", { style: "currency", currency: "EUR" })}
                  </div>
                </div>
                <button
                  className="btn btn-danger pf-delete-btn"
                  onClick={e => { e.stopPropagation(); handleDelete(p.id); }}
                  title="Archiver"
                >✕</button>
              </div>
            ))}
          </div>

          {/* Detail */}
          {selected && (
            <div className="portfolio-detail">
              <div className="card">
                <div className="pf-detail-header">
                  <div>
                    <div className="section-title">{selected.name}</div>
                    <div className="text-secondary" style={{ fontSize: "0.8rem" }}>
                      Créé le {new Date(selected.created_at).toLocaleDateString("fr-FR")}
                    </div>
                  </div>
                  <div className="pf-detail-val mono">
                    {selected.total_value.toLocaleString("fr-FR", { style: "currency", currency: "EUR" })}
                  </div>
                </div>

                <hr className="divider" />

                <div className="section-title" style={{ marginBottom: 16 }}>Répartition des actifs</div>

                {/* Bar chart */}
                <div className="pf-bar-chart">
                  {selected.allocations.map(a => (
                    <div
                      key={a.asset_class}
                      className="pf-bar-segment"
                      style={{
                        width: `${a.percentage}%`,
                        background: ASSET_COLORS[a.asset_class],
                      }}
                      title={`${ASSET_LABELS[a.asset_class]} — ${a.percentage}%`}
                    />
                  ))}
                </div>

                <div className="pf-alloc-grid">
                  {selected.allocations.map(a => (
                    <div key={a.asset_class} className="pf-alloc-item">
                      <div className="pf-alloc-top">
                        <span className="pf-alloc-dot" style={{ background: ASSET_COLORS[a.asset_class] }} />
                        <span className="pf-alloc-label">{ASSET_LABELS[a.asset_class]}</span>
                      </div>
                      <div className="pf-alloc-pct mono">{a.percentage}%</div>
                      <div className="pf-alloc-amount mono text-secondary">
                        {a.amount.toLocaleString("fr-FR", { style: "currency", currency: "EUR" })}
                      </div>
                      <div className="pf-alloc-ret text-green mono">+{a.expected_return}% / an</div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="pf-actions">
                <Link
                  to={`/simulations?portfolio=${selected.id}`}
                  className="btn btn-primary"
                >
                  ◎ Simuler ce portefeuille
                </Link>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
