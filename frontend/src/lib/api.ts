import { Company, HistoryItem } from "./types";

const BASE = "/api";

export async function searchCompany(name: string): Promise<Company> {
  const res = await fetch(`${BASE}/company/search?q=${encodeURIComponent(name)}`);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "请求失败" }));
    throw new Error(err.detail || "请求失败");
  }
  return res.json();
}

export async function getHistory(limit = 20): Promise<HistoryItem[]> {
  const res = await fetch(`${BASE}/history?limit=${limit}`);
  if (!res.ok) return [];
  return res.json();
}

export async function clearHistory(): Promise<void> {
  const res = await fetch(`${BASE}/history`, { method: "DELETE" });
  if (!res.ok) throw new Error("清除失败");
}

export async function deleteHistoryItem(id: number): Promise<void> {
  const res = await fetch(`${BASE}/history/${id}`, { method: "DELETE" });
  if (!res.ok) throw new Error("删除失败");
}
