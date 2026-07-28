import axios from "axios";

// In production, VITE_API_URL points at the deployed backend (e.g.
// https://webapp-rolelens.onrender.com). Locally, it's unset, so we fall
// back to the "/api" path that Vite's dev server proxies to localhost:5000.
const baseURL = import.meta.env.VITE_API_URL
  ? `${import.meta.env.VITE_API_URL}/api`
  : "/api";

const client = axios.create({
  baseURL,
  withCredentials: true, // send/receive the session cookie
  timeout: 20000,
});

// Normalize errors so components can always read err.message safely
client.interceptors.response.use(
  (res) => res,
  (err) => {
    const message =
      err.response?.data?.error ||
      (err.code === "ECONNABORTED" ? "That took too long. Please try again." : "Something went wrong. Please try again.");
    return Promise.reject(new Error(message));
  }
);

export default client;