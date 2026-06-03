"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { Search, Loader2, Clock, ChevronRight, Trash2, X } from "lucide-react";
import {
  searchCompany, getHistory, clearHistory, deleteHistoryItem,
} from "@/lib/api";
import { Company, HistoryItem } from "@/lib/types";
import CompanyCard from "@/components/CompanyCard";

const SUGGESTIONS = ["字节跳动", "美团", "腾讯", "小米", "三只松鼠", "完美世界"];

function colorClass(c: string | null): string {
  switch (c) {
    case "green": return "text-green-400";
    case "blue": return "text-blue-400";
    case "yellow": return "text-yellow-400";
    case "orange": return "text-orange-400";
    case "red": return "text-red-400";
    default: return "text-slate-400";
  }
}

function fmtTime(iso: string): string {
  const d = new Date(iso);
  const diff = (Date.now() - d.getTime()) / 1000;
  if (diff < 60) return "刚刚";
  if (diff < 3600) return `${Math.floor(diff / 60)} 分钟前`;
  if (diff < 86400) return `${Math.floor(diff / 3600)} 小时前`;
  if (diff < 86400 * 7) return `${Math.floor(diff / 86400)} 天前`;
  return d.toLocaleDateString("zh-CN");
}

export default function Home() {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [company, setCompany] = useState<Company | null>(null);
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [confirmClear, setConfirmClear] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const refreshHistory = useCallback(() => {
    getHistory(20).then(setHistory).catch(() => {});
  }, []);

  useEffect(() => { refreshHistory(); }, [refreshHistory]);

  async function handleSearch(name?: string) {
    const q = (name || query).trim();
    if (!q) return;
    setLoading(true);
    setError(null);
    setCompany(null);
    try {
      const result = await searchCompany(q);
      setCompany(result);
      setQuery(q);
      refreshHistory();
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "查询失败，请稍后重试");
    } finally {
      setLoading(false);
    }
  }

  async function handleClearAll() {
    if (!confirmClear) {
      setConfirmClear(true);
      setTimeout(() => setConfirmClear(false), 3000);
      return;
    }
    try {
      await clearHistory();
      setHistory([]);
      setConfirmClear(false);
    } catch (e) {
      console.error(e);
    }
  }

  async function handleDeleteOne(e: React.MouseEvent, id: number) {
    e.stopPropagation();
    try {
      await deleteHistoryItem(id);
      setHistory(history.filter((h) => h.id !== id));
    } catch (err) {
      console.error(err);
    }
  }

  return (
    <main className="min-h-screen bg-gradient-to-b from-slate-900 to-slate-800">
      {/* Hero */}
      <div className="pt-16 pb-12 px-4 text-center">
        <h1 className="text-4xl font-bold text-white mb-3">JobCheck</h1>
        <p className="text-slate-400 text-lg mb-10">
          求职前先查公司，公司画像 · 上市状态 · 规模年限 一目了然
        </p>

        <div className="max-w-xl mx-auto">
          <div className="relative flex items-center bg-white rounded-2xl shadow-2xl overflow-hidden">
            <Search className="absolute left-4 w-5 h-5 text-gray-400 pointer-events-none" />
            <input
              ref={inputRef}
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleSearch()}
              placeholder="输入公司名称，如：字节跳动"
              className="flex-1 pl-12 pr-4 py-4 text-gray-800 text-base outline-none bg-transparent"
            />
            <button
              onClick={() => handleSearch()}
              disabled={loading || !query.trim()}
              className="m-2 px-5 py-2.5 bg-slate-800 text-white rounded-xl font-medium hover:bg-slate-700 disabled:opacity-40 transition-colors flex items-center gap-2"
            >
              {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : null}
              {loading ? "查询中..." : "查询"}
            </button>
          </div>

          <div className="mt-4 flex flex-wrap justify-center gap-2">
            {SUGGESTIONS.map((s) => (
              <button
                key={s}
                onClick={() => { setQuery(s); handleSearch(s); }}
                className="px-3 py-1 text-sm text-slate-300 bg-slate-700/50 rounded-full hover:bg-slate-600 transition-colors"
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-2xl mx-auto px-4 pb-16">
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-xl p-4 mb-6 text-red-700 text-sm">
            {error}
          </div>
        )}

        {loading && (
          <div className="bg-white rounded-2xl p-8 flex flex-col items-center gap-4 shadow-sm">
            <Loader2 className="w-10 h-10 animate-spin text-slate-400" />
            <div className="text-center">
              <p className="text-gray-600 font-medium">正在查询公开数据...</p>
              <p className="text-gray-400 text-sm mt-1">百度百科 + Wikidata，约 3-8 秒</p>
            </div>
          </div>
        )}

        {company && !loading && (
          <>
            <CompanyCard company={company} />
            <div className="mt-4 text-center">
              <button
                onClick={() => { setCompany(null); refreshHistory(); }}
                className="text-sm text-slate-400 hover:text-slate-200"
              >
                ← 返回查询历史
              </button>
            </div>
          </>
        )}

        {/* 查询历史 */}
        {!company && !loading && (
          <div className="mt-2">
            <div className="flex items-center justify-between mb-3 px-1">
              <div className="flex items-center gap-2">
                <Clock className="w-4 h-4 text-slate-400" />
                <span className="text-sm text-slate-400">
                  查询历史 {history.length > 0 && `(${history.length})`}
                </span>
              </div>
              {history.length > 0 && (
                <button
                  onClick={handleClearAll}
                  className={`flex items-center gap-1 text-xs px-2.5 py-1 rounded-md transition-colors ${
                    confirmClear
                      ? "bg-red-500/20 text-red-300 border border-red-500/40"
                      : "text-slate-400 hover:text-red-300 hover:bg-white/5"
                  }`}
                >
                  <Trash2 className="w-3 h-3" />
                  {confirmClear ? "再点一次确认清空" : "清除全部"}
                </button>
              )}
            </div>

            {history.length > 0 ? (
              <div className="space-y-2">
                {history.map((h) => (
                  <div
                    key={h.id}
                    className="group bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl overflow-hidden transition-colors"
                  >
                    <div className="flex items-center">
                      <button
                        onClick={() => handleSearch(h.query)}
                        className="flex-1 px-4 py-3 flex items-center justify-between min-w-0"
                      >
                        <div className="flex items-center gap-3 min-w-0">
                          <span className="text-white font-medium truncate">{h.query}</span>
                          {h.industry && (
                            <span className="hidden sm:inline text-xs text-slate-400 bg-slate-700 px-2 py-0.5 rounded shrink-0">
                              {h.industry}
                            </span>
                          )}
                        </div>
                        <div className="flex items-center gap-3 shrink-0 ml-2">
                          <span className="text-xs text-slate-500 hidden sm:inline">
                            {fmtTime(h.searched_at)}
                          </span>
                          {h.health_score !== null && (
                            <span className={`text-sm font-bold ${colorClass(h.score_color)}`}>
                              {h.health_score}
                            </span>
                          )}
                          <ChevronRight className="w-4 h-4 text-slate-500" />
                        </div>
                      </button>
                      <button
                        onClick={(e) => handleDeleteOne(e, h.id)}
                        title="删除此记录"
                        className="px-3 py-3 text-slate-500 hover:text-red-400 opacity-0 group-hover:opacity-100 transition-opacity"
                      >
                        <X className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center text-slate-500 mt-12">
                <p className="text-5xl mb-4">🔍</p>
                <p>输入公司名称开始查询</p>
              </div>
            )}
          </div>
        )}
      </div>
    </main>
  );
}
