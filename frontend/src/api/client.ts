import type { DailyTrend, PaymentType, SearchResponse, SummaryStats, TripDetail, Zone, ZoneStat } from "./types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api";
const TOKEN_STORAGE_KEY = "data-explorer.access-token";

export function getStoredAccessToken() {
  return window.localStorage.getItem(TOKEN_STORAGE_KEY) ?? "";
}

export function storeAccessToken(token: string) {
  if (token.trim()) {
    window.localStorage.setItem(TOKEN_STORAGE_KEY, token.trim());
    return;
  }
  window.localStorage.removeItem(TOKEN_STORAGE_KEY);
}

function authHeaders(token: string) {
  const trimmed = token.trim();
  return trimmed ? { Authorization: `Bearer ${trimmed}` } : undefined;
}

async function request<T>(path: string, token: string): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, { headers: authHeaders(token) });
  if (!response.ok) {
    throw new Error(`API request failed with status ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function searchTrips(params: URLSearchParams, token: string) {
  return request<SearchResponse>(`/search?${params.toString()}`, token);
}

export function getTrip(id: string, token: string) {
  return request<TripDetail>(`/records/${id}`, token);
}

export function getZones(token: string) {
  return request<Zone[]>("/lookups/zones", token);
}

export function getPaymentTypes(token: string) {
  return request<PaymentType[]>("/lookups/payment-types", token);
}

export function getSummary(token: string) {
  return request<SummaryStats>("/statistics/summary", token);
}

export function getTopZones(zoneType: "pickup" | "dropoff", token: string) {
  return request<ZoneStat[]>(`/statistics/top-zones?zone_type=${zoneType}&limit=10`, token);
}

export function getDailyTrends(token: string) {
  return request<DailyTrend[]>("/statistics/daily-trends", token);
}
