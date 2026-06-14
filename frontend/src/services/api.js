const BASE = "http://localhost:8000/api/v1";

function getToken() {
  return localStorage.getItem("token");
}

function headers(auth = true) {
  const h = { "Content-Type": "application/json" };
  if (auth) h["Authorization"] = `Bearer ${getToken()}`;
  return h;
}

async function request(method, path, body = null, auth = true) {
  const opts = { method, headers: headers(auth) };
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch(`${BASE}${path}`, opts);
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Erreur API");
  return data;
}

// Auth
export const register = (d) =>
  request("POST", "/auth/register", d, false);

export const login = async (email, password) => {
  const form = new URLSearchParams({ username: email, password });
  const res = await fetch(`${BASE}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: form,
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Identifiants incorrects");
  return data;
};

// Client
export const getMe = () => request("GET", "/clients/me");
export const updateMe = (d) => request("PATCH", "/clients/me", d);

// Profile
export const getProfile = () => request("GET", "/profiles/");
export const createProfile = (d) => request("POST", "/profiles/", d);
export const getRecommendation = () => request("GET", "/profiles/recommendation");

// Portfolios
export const getPortfolios = () => request("GET", "/portfolios/");
export const createPortfolio = (d) => request("POST", "/portfolios/", d);
export const getPortfolio = (id) => request("GET", `/portfolios/${id}`);
export const deletePortfolio = (id) => request("DELETE", `/portfolios/${id}`);

// Simulations
export const runSimulation = (portfolioId, d) =>
  request("POST", `/portfolios/${portfolioId}/simulations`, d);
export const getSimulations = (portfolioId) =>
  request("GET", `/portfolios/${portfolioId}/simulations`);
