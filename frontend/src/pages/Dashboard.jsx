import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { getProfile, getPortfolios, getRecommendation } from "../services/api";
import "./Dashboard.css";

const PROFILE_LABELS = {
  conservateur: { label: "Conservateur", badge: "badge-blue" },
  modere:       { label: "Modéré",        badge: "badge-blue" },
  equilibre:    { label: "Équilibré",     badge: "badge-green" },
  dynamique:    { label: "Dynamique",     badge: "badge-gold" },
  agressif:     { label: "Agressif",      badge: "badge-red" },
};

const ASSET_COLORS = {
  actions:           "#3b82f6",
  obligations:       "#10b981",
  immobilier:        "#f59e0b",
  matieres_premieres:"#8b5cf6",
  cash:              "#6b7280",
  crypto:            "#ef4444",
};

const ASSET_LABELS = {
  actions:           "Actions",
  obligations:       "Obligations",
  immobilier:        "Immobilier",
  matieres_premieres:"Matières premières",
  cash:              "Liquidités",
  crypto:            "Crypto",
};

export default function Dashboard() {
  const { user } = useAuth();
  const [profile, setProfile] = useState(null);
  const [portfolios, setPortfolios] = useState([]);
  const [reco, setReco] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      getProfile().catch(() => null),
      getPortfolios().catch(() => []),
    ]).then(([p, pf]) => {
      setProfile(p);
      setPortfolios(pf);
      if (p) getRecommendation().then(setReco).catch(() => {});
    }).finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="loading-screen"><span className="spinner" /> Chargement…</div>;

  const totalValue = portfolios.reduce((s, p) => s + p.total_value, 0);
  const pInfo = profile ? PROFILE_LABELS[profile.risk_profile] : null;

  return (
    <div className="dashboard">
      {/* Header */}
      <div className="dash-header">
        <div>
          <h1>Bonjour, {user?.first_name} 👋</h1>
          <p className="text-secondary" style={{ marginTop: 4, fontSize: "0.9rem" }}>
            Voici un aperçu de votre espace investisseur
          </p>
        </div>
        {!profile && (
          <Link to="/profile" className="btn btn-primary">
            Compléter mon profil →
          </Link>
        )}
      </div>

      {/* KPI row */}
      <div className="kpi-row">
        <div className="kpi-card">
          <div className="kpi-label">Valeur totale</div>
          <div className="kpi-value mono">
            {totalValue.toLocaleString("fr-FR", { style: "currency", currency: "EUR" })}
          </div>
          <div className="kpi-sub">{portfolios.length} portefeuille{portfolios.length !== 1 ? "s" : ""}</div>
        </div>

        <div className="kpi-card">
          <div className="kpi-label">Profil de risque</div>
          <div className="kpi-value">
            {pInfo
              ? <span className={`badge ${pInfo.badge}`} style={{ fontSize: "0.95rem", padding: "4px 14px" }}>{pInfo.label}</span>
              : <span className="text-muted" style={{ fontSize: "0.9rem" }}>Non défini</span>
            }
          </div>
          <div className="kpi-sub">{profile ? `Score : ${profile.score}/100` : "Questionnaire requis"}</div>
        </div>

        <div className="kpi-card">
          <div className="kpi-label">Rendement attendu</div>
          <div className="kpi-value mono text-green">
            {reco ? `${reco.expected_annual_return}% / an` : "—"}
          </div>
          <div className="kpi-sub">{reco ? `Volatilité : ${reco.portfolio_volatility}%` : "Profil requis"}</div>
        </div>

        <div className="kpi-card">
          <div className="kpi-label">Horizon</div>
          <div className="kpi-value mono">
            {profile ? `${profile.investment_horizon_years} ans` : "—"}
          </div>
          <div className="kpi-sub">
            {profile
              ? `Capital : ${profile.initial_capital.toLocaleString("fr-FR")} €`
              : "Profil requis"}
          </div>
        </div>
      </div>

      <div className="dash-grid">
        {/* Allocation */}
        {reco && (
          <div className="card">
            <div className="section-title">Allocation recommandée</div>
            <div className="section-sub">Répartition selon votre profil {pInfo?.label}</div>
            <div className="alloc-list">
              {reco.allocations.map((a) => (
                <div key={a.asset_class} className="alloc-row">
                  <div className="alloc-info">
                    <span
                      className="alloc-dot"
                      style={{ background: ASSET_COLORS[a.asset_class] }}
                    />
                    <span className="alloc-name">{ASSET_LABELS[a.asset_class]}</span>
                  </div>
                  <div className="alloc-bar-wrap">
                    <div
                      className="alloc-bar"
                      style={{
                        width: `${a.percentage}%`,
                        background: ASSET_COLORS[a.asset_class],
                      }}
                    />
                  </div>
                  <div className="alloc-pct mono">{a.percentage}%</div>
                  <div className="alloc-ret text-green mono">+{a.expected_return}%</div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Portfolios */}
        <div className="card">
          <div className="dash-card-header">
            <div>
              <div className="section-title">Mes portefeuilles</div>
              <div className="section-sub">Actifs en cours</div>
            </div>
            <Link to="/portfolios" className="btn btn-ghost" style={{ fontSize: "0.8rem", padding: "6px 12px" }}>
              Gérer →
            </Link>
          </div>
          {portfolios.length === 0 ? (
            <div className="empty-state">
              <div className="empty-icon">◉</div>
              <p>Aucun portefeuille créé</p>
              {profile
                ? <Link to="/portfolios" className="btn btn-primary" style={{ marginTop: 12 }}>Créer un portefeuille</Link>
                : <Link to="/profile" className="btn btn-ghost" style={{ marginTop: 12 }}>Définir mon profil d'abord</Link>
              }
            </div>
          ) : (
            <div className="portfolio-list">
              {portfolios.slice(0, 4).map((p) => (
                <div key={p.id} className="portfolio-row">
                  <div className="portfolio-icon">◉</div>
                  <div className="portfolio-info">
                    <div className="portfolio-name">{p.name}</div>
                    <div className="portfolio-date text-muted">
                      {new Date(p.created_at).toLocaleDateString("fr-FR")}
                    </div>
                  </div>
                  <div className="portfolio-value mono">
                    {p.total_value.toLocaleString("fr-FR", { style: "currency", currency: "EUR" })}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Steps guide */}
        {!profile && (
          <div className="card guide-card">
            <div className="section-title">Par où commencer ?</div>
            <div className="section-sub">3 étapes pour investir intelligemment</div>
            <div className="steps">
              <div className="step">
                <div className="step-num">01</div>
                <div>
                  <div className="step-title">Complétez le questionnaire</div>
                  <div className="step-desc text-secondary">Évaluez votre tolérance au risque et vos objectifs</div>
                </div>
              </div>
              <div className="step">
                <div className="step-num">02</div>
                <div>
                  <div className="step-title">Créez un portefeuille</div>
                  <div className="step-desc text-secondary">Allocation automatique selon votre profil</div>
                </div>
              </div>
              <div className="step">
                <div className="step-num">03</div>
                <div>
                  <div className="step-title">Simulez vos rendements</div>
                  <div className="step-desc text-secondary">Scénarios pessimiste, réaliste et optimiste</div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
