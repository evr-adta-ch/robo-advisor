import { useState, useEffect } from "react";
import { getProfile, createProfile, getRecommendation } from "../services/api";
import "./Profile.css";

const RISK_INFO = {
  conservateur: { color: "#3b82f6", label: "Conservateur", desc: "Préservation du capital, faible exposition aux marchés." },
  modere:       { color: "#10b981", label: "Modéré",        desc: "Équilibre sécurité/croissance sur le moyen terme." },
  equilibre:    { color: "#10b981", label: "Équilibré",     desc: "Mix actions/obligations pour un bon rapport risque/rendement." },
  dynamique:    { color: "#f59e0b", label: "Dynamique",     desc: "Orienté croissance, forte part actions et alternatifs." },
  agressif:     { color: "#ef4444", label: "Agressif",      desc: "Maximisation du rendement, haute volatilité." },
};

const SLIDER_LABELS = {
  loss_tolerance:     ["Très faible", "Faible", "Modérée", "Élevée", "Très élevée"],
  financial_knowledge:["Débutant", "Notions de base", "Intermédiaire", "Avancé", "Expert"],
  income_stability:   ["Très instable", "Instable", "Neutre", "Stable", "Très stable"],
};

export default function Profile() {
  const [profile, setProfile] = useState(null);
  const [reco, setReco] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [success, setSuccess] = useState("");
  const [error, setError] = useState("");

  const [form, setForm] = useState({
    investment_horizon_years: 10,
    monthly_income: 3500,
    monthly_savings: 500,
    initial_capital: 10000,
    investment_goals: "",
    loss_tolerance: 3,
    financial_knowledge: 2,
    income_stability: 3,
    emergency_fund_months: 3,
  });

  useEffect(() => {
    getProfile()
      .then((p) => {
        setProfile(p);
        setForm((f) => ({
          ...f,
          investment_horizon_years: p.investment_horizon_years,
          monthly_income: p.monthly_income,
          monthly_savings: p.monthly_savings,
          initial_capital: p.initial_capital,
          investment_goals: p.investment_goals || "",
        }));
        return getRecommendation();
      })
      .then(setReco)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const set = (k) => (e) =>
    setForm({ ...form, [k]: isNaN(e.target.value) ? e.target.value : parseFloat(e.target.value) });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(""); setSuccess(""); setSaving(true);
    try {
      const p = await createProfile(form);
      setProfile(p);
      const r = await getRecommendation();
      setReco(r);
      setSuccess("Profil mis à jour avec succès !");
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <div className="loading-screen"><span className="spinner" /> Chargement…</div>;

  const ri = reco ? RISK_INFO[reco.risk_profile] : null;

  return (
    <div className="profile-page">
      <div className="page-header">
        <h1>Profil de risque</h1>
        <p className="text-secondary">Répondez au questionnaire pour obtenir votre allocation personnalisée</p>
      </div>

      <div className="profile-grid">
        {/* Form */}
        <div className="card">
          <div className="section-title">Questionnaire investisseur</div>
          <div className="section-sub">Ces informations déterminent votre score de risque</div>

          {error && <div className="error-msg">{error}</div>}
          {success && <div className="success-msg">{success}</div>}

          <form onSubmit={handleSubmit}>
            <div className="form-section-label">Situation financière</div>
            <div className="form-row">
              <div className="form-group">
                <label>Revenu mensuel net (€)</label>
                <input type="number" value={form.monthly_income} onChange={set("monthly_income")} min={0} required />
              </div>
              <div className="form-group">
                <label>Épargne mensuelle (€)</label>
                <input type="number" value={form.monthly_savings} onChange={set("monthly_savings")} min={0} required />
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Capital initial (€)</label>
                <input type="number" value={form.initial_capital} onChange={set("initial_capital")} min={0} required />
              </div>
              <div className="form-group">
                <label>Fonds d'urgence (mois)</label>
                <input type="number" value={form.emergency_fund_months} onChange={set("emergency_fund_months")} min={0} max={24} required />
              </div>
            </div>

            <hr className="divider" />
            <div className="form-section-label">Horizon & objectifs</div>
            <div className="form-group">
              <label>Horizon d'investissement</label>
              <div className="slider-row">
                <input
                  type="range" min={1} max={30}
                  value={form.investment_horizon_years}
                  onChange={set("investment_horizon_years")}
                  className="slider"
                />
                <span className="slider-val mono">{form.investment_horizon_years} ans</span>
              </div>
            </div>
            <div className="form-group">
              <label>Objectifs d'investissement</label>
              <input
                type="text"
                value={form.investment_goals}
                onChange={set("investment_goals")}
                placeholder="Ex: retraite à 55 ans, achat immobilier…"
              />
            </div>

            <hr className="divider" />
            <div className="form-section-label">Tolérance au risque</div>

            {[
              { key: "loss_tolerance",      label: "Tolérance aux pertes" },
              { key: "financial_knowledge", label: "Niveau de connaissance financière" },
              { key: "income_stability",    label: "Stabilité de vos revenus" },
            ].map(({ key, label }) => (
              <div className="form-group" key={key}>
                <label>{label}</label>
                <div className="slider-row">
                  <input
                    type="range" min={1} max={5}
                    value={form[key]}
                    onChange={set(key)}
                    className="slider"
                  />
                  <span className="slider-val">{SLIDER_LABELS[key][form[key] - 1]}</span>
                </div>
                <div className="slider-ticks">
                  {[1,2,3,4,5].map(n => (
                    <span key={n} className={form[key] >= n ? "tick active" : "tick"} />
                  ))}
                </div>
              </div>
            ))}

            <button
              type="submit"
              className="btn btn-primary"
              style={{ marginTop: 8, width: "100%", justifyContent: "center", padding: "12px" }}
              disabled={saving}
            >
              {saving ? <><span className="spinner" /> Calcul en cours…</> : "Calculer mon profil de risque"}
            </button>
          </form>
        </div>

        {/* Result */}
        <div className="profile-result-col">
          {ri ? (
            <>
              <div className="card profile-result-card" style={{ borderColor: ri.color + "44" }}>
                <div className="profile-score-label">Score de risque</div>
                <div className="profile-score-ring" style={{ "--ring-color": ri.color }}>
                  <svg viewBox="0 0 100 100">
                    <circle cx="50" cy="50" r="42" fill="none" stroke="var(--bg-elevated)" strokeWidth="8" />
                    <circle
                      cx="50" cy="50" r="42" fill="none"
                      stroke={ri.color} strokeWidth="8"
                      strokeDasharray={`${(profile?.score / 100) * 264} 264`}
                      strokeLinecap="round"
                      transform="rotate(-90 50 50)"
                      style={{ filter: `drop-shadow(0 0 6px ${ri.color}88)` }}
                    />
                  </svg>
                  <div className="score-center">
                    <div className="score-val mono">{profile?.score}</div>
                    <div className="score-max text-muted">/100</div>
                  </div>
                </div>
                <div className="profile-badge" style={{ background: ri.color + "22", color: ri.color, border: `1px solid ${ri.color}44` }}>
                  {ri.label}
                </div>
                <p className="profile-desc text-secondary">{ri.desc}</p>
              </div>

              <div className="card">
                <div className="section-title">Allocation recommandée</div>
                <div className="reco-stats">
                  <div className="reco-stat">
                    <div className="reco-stat-val mono text-green">+{reco.expected_annual_return}%</div>
                    <div className="reco-stat-lbl">Rendement annuel</div>
                  </div>
                  <div className="reco-stat">
                    <div className="reco-stat-val mono text-gold">{reco.portfolio_volatility}%</div>
                    <div className="reco-stat-lbl">Volatilité</div>
                  </div>
                </div>
                <p className="text-secondary" style={{ fontSize: "0.82rem", lineHeight: 1.6 }}>{reco.description}</p>
              </div>
            </>
          ) : (
            <div className="card empty-result-card">
              <div className="empty-icon" style={{ fontSize: "3rem", marginBottom: 16 }}>◈</div>
              <h3>Votre profil apparaîtra ici</h3>
              <p className="text-secondary" style={{ fontSize: "0.85rem", marginTop: 8 }}>
                Remplissez le questionnaire pour obtenir votre score de risque et l'allocation recommandée.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
