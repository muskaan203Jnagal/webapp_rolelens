import axios from "axios";

const client = axios.create({
  baseURL: "/api",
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
