import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { register, login, getMe } from "../services/api";
import { useAuth } from "../context/AuthContext";
import "./Auth.css";

export default function Register() {
  const [form, setForm] = useState({ email: "", password: "", first_name: "", last_name: "", age: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const { signin } = useAuth();
  const navigate = useNavigate();

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await register({ ...form, age: parseInt(form.age) });
      const { access_token } = await login(form.email, form.password);
      localStorage.setItem("token", access_token);
      const user = await getMe();
      signin(access_token, user);
      navigate("/profile");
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
          <h1>Démarrez<br /><span className="accent-text">en 2 minutes</span></h1>
          <p>Créez votre compte, complétez le questionnaire de risque et obtenez votre allocation personnalisée.</p>
        </div>
      </div>

      <div className="auth-right">
        <div className="auth-card">
          <h2>Créer un compte</h2>
          <p className="auth-sub">Commencez à investir intelligemment</p>

          {error && <div className="error-msg">{error}</div>}

          <form onSubmit={handleSubmit}>
            <div className="form-row">
              <div className="form-group">
                <label>Prénom</label>
                <input value={form.first_name} onChange={set("first_name")} placeholder="Alice" required />
              </div>
              <div className="form-group">
                <label>Nom</label>
                <input value={form.last_name} onChange={set("last_name")} placeholder="Dupont" required />
              </div>
            </div>
            <div className="form-group">
              <label>Email</label>
              <input type="email" value={form.email} onChange={set("email")} placeholder="alice@exemple.fr" required />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Mot de passe</label>
                <input type="password" value={form.password} onChange={set("password")} placeholder="min. 8 caractères" required minLength={8} />
              </div>
              <div className="form-group">
                <label>Âge</label>
                <input type="number" value={form.age} onChange={set("age")} placeholder="35" required min={18} max={100} />
              </div>
            </div>
            <button
              type="submit"
              className="btn btn-primary"
              style={{ width: "100%", justifyContent: "center", padding: "12px" }}
              disabled={loading}
            >
              {loading ? <><span className="spinner" /> Création…</> : "Créer mon compte"}
            </button>
          </form>

          <p className="auth-switch">
            Déjà un compte ? <Link to="/login">Se connecter</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
