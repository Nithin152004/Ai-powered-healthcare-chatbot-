import axios from "axios";

const baseURL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export const api = axios.create({
  baseURL,
  headers: { "Content-Type": "application/json" },
});

export function setAuthToken(token: string | null) {
  if (token) {
    api.defaults.headers.common.Authorization = `Bearer ${token}`;
    if (typeof window !== "undefined") {
      localStorage.setItem("mediai_token", token);
    }
  } else {
    delete api.defaults.headers.common.Authorization;
    if (typeof window !== "undefined") {
      localStorage.removeItem("mediai_token");
    }
  }
}

export function loadStoredToken() {
  if (typeof window === "undefined") return;
  const t = localStorage.getItem("mediai_token");
  if (t) api.defaults.headers.common.Authorization = `Bearer ${t}`;
}
