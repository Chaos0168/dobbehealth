import axios from "axios";

// VITE_BACKEND_URL overrides; otherwise production builds use the Render backend.
// (The old VITE_API_URL variable on Vercel still points at the retired Railway backend.)
const api = axios.create({
  baseURL:
    import.meta.env.VITE_BACKEND_URL ||
    (import.meta.env.PROD
      ? "https://dobbe-backend.onrender.com/api"
      : "http://localhost:8000/api"),
});

// Attach JWT token to every request automatically
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// If 401 → token expired → force logout
api.interceptors.response.use(
  (r) => r,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.clear();
      window.location.href = "/login";
    }
    return Promise.reject(err);
  }
);

export default api;
