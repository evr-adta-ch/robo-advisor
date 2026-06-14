import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { login, getMe } from "../services/api";
import { useAuth } from "../context/AuthContext";
import "./Auth.css";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const { signin } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const { access_token } = await login(email, password);
      const user = await (async () => {
        localStorage.setItem("token", access_token);
        return getMe();
      })();
      signin(access_token, user);
      navigate("/dashboard");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-left">
        <div className="auth-brand">
          <span className="auth-logo-icon">◈</span>
          <span className="auth-logo-text">RoboAdvisor</span>
        </div>
        <div className="auth-hero">
          <h1>Votre patrimoine,<br /><span className="accent-text">piloté par l'IA</span></h1>
          <p>Allocation automatique, simulation de rendement et suivi de portefeuille — tout en un.</p>
        </div>
        <div className="auth-stats">
          <div className="stat-chip"><span className="stat-val">5</span><span className="stat-lbl">Profils de risque</span></div>
          <div className="stat-chip"><span className="stat-val">6</span><span className="stat-lbl">Classes d'actifs</span></div>
          <div className="stat-chip"><span className="stat-val">3</span><span className="stat-lbl">Scénarios</span></div>
        </div>
      </div>

      <div className="auth-right">
        <div className="auth-card">
          <h2>Connexion</h2>
          <p className="auth-sub">Accédez à votre espace investisseur</p>

          {error && <div className="error-msg">{error}</div>}

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label>Email</label>
              <input
                type="email"
                value={email}
                onChange={e => setEmail(e.target.value)}
                placeholder="vous@exemple.fr"
                required
              />
            </div>
            <div className="form-group">
              <label>Mot de passe</label>
              <input
                type="password"
                value={password}
                onChange={e => setPassword(e.target.value)}
                placeholder="••••••••"
                required
              />
            </div>
            <button
              type="submit"
              className="btn btn-primary"
              style={{ width: "100%", justifyContent: "center", padding: "12px" }}
              disabled={loading}
            >
              {loading ? <><span className="spinner" /> Connexion…</> : "Se connecter"}
            </button>
          </form>

          <p className="auth-switch">
            Pas encore de compte ? <Link to="/register">Créer un compte</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
