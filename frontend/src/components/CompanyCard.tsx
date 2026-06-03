"use client";

import { Company } from "@/lib/types";
import ScoreRing from "./ScoreRing";
import {
  Building2, MapPin, Calendar, Users, Briefcase, TrendingUp,
  ExternalLink, AlertCircle, ChevronDown, ChevronUp, BadgeCheck
} from "lucide-react";
import { useState } from "react";

interface Props {
  company: Company;
}

export default function CompanyCard({ company }: Props) {
  const [showBreakdown, setShowBreakdown] = useState(false);

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
      {/* Header */}
      <div className="bg-gradient-to-r from-slate-800 to-slate-700 p-6 text-white">
        <div className="flex items-start justify-between gap-4">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2">
              <h2 className="text-xl font-bold truncate">{company.full_name || company.name}</h2>
              {company.is_listed && (
                <span className="shrink-0 flex items-center gap-1 px-2 py-0.5 bg-emerald-500/20 text-emerald-300 rounded text-xs">
                  <BadgeCheck className="w-3 h-3" /> 已上市
                </span>
              )}
              {!company.is_listed && company.funding_round && (
                <span className="shrink-0 px-2 py-0.5 bg-blue-500/20 text-blue-300 rounded text-xs">
                  {company.funding_round}
                </span>
              )}
            </div>
            <div className="flex flex-wrap items-center gap-x-3 gap-y-1 mt-2 text-sm text-slate-300">
              {company.industry && (
                <span className="flex items-center gap-1"><Briefcase className="w-3.5 h-3.5" />{company.industry}</span>
              )}
              {company.headquarters && (
                <span className="flex items-center gap-1"><MapPin className="w-3.5 h-3.5" />{company.headquarters}</span>
              )}
              {company.established_date && (
                <span className="flex items-center gap-1"><Calendar className="w-3.5 h-3.5" />{company.established_date}</span>
              )}
            </div>
          </div>
          <ScoreRing
            score={company.health_score ?? 0}
            label={company.score_label ?? "未知"}
            color={company.score_color ?? "blue"}
          />
        </div>
      </div>

      {/* 未收录提示 */}
      {!company.data_found && (
        <div className="bg-orange-50 border-b border-orange-100 px-6 py-3 flex items-start gap-2">
          <AlertCircle className="w-4 h-4 text-orange-500 mt-0.5 shrink-0" />
          <p className="text-sm text-orange-700">
            权威数据源（维基百科 / Wikidata）未收录该公司。可能是小微企业、新公司，或名称不完整。求职时请通过工商系统等渠道进一步核实。
          </p>
        </div>
      )}

      {/* 简介 */}
      {company.description && (
        <div className="px-6 pt-5">
          <p className="text-sm text-gray-600 leading-relaxed line-clamp-4">{company.description}</p>
        </div>
      )}

      {/* 关键事实 */}
      <div className="p-6 grid grid-cols-2 md:grid-cols-4 gap-4">
        <Fact icon={<Users className="w-4 h-4 text-purple-500" />} label="员工规模"
          value={company.employee_count ? `${Number(company.employee_count).toLocaleString()} 人` : "未知"} />
        <Fact icon={<TrendingUp className="w-4 h-4 text-blue-500" />} label="资本层级"
          value={company.is_listed ? `上市 · ${company.stock_exchange ?? ""}` : "未上市/未知"} />
        <Fact icon={<Building2 className="w-4 h-4 text-teal-500" />} label="公司性质"
          value={company.legal_form ?? "未知"} />
        <Fact icon={<Briefcase className="w-4 h-4 text-amber-500" />} label="法定代表人"
          value={company.legal_person ?? company.parent_company ?? "—"} />
      </div>

      {/* 经营范围 */}
      {company.business_scope && (
        <div className="px-6 pb-4">
          <div className="text-xs text-gray-500 mb-1">经营范围</div>
          <p className="text-sm text-gray-700 leading-relaxed line-clamp-3">
            {company.business_scope}
          </p>
        </div>
      )}

      {/* 创始人 + 官网 */}
      <div className="px-6 pb-5 flex flex-wrap items-center gap-x-6 gap-y-2 text-sm">
        {company.founders?.length ? (
          <div>
            <span className="text-gray-400">创始人：</span>
            <span className="text-gray-700">{company.founders.join("、")}</span>
          </div>
        ) : null}
        {company.official_website && (
          <a href={company.official_website} target="_blank" rel="noreferrer"
            className="flex items-center gap-1 text-blue-600 hover:underline">
            <ExternalLink className="w-3.5 h-3.5" /> 官网
          </a>
        )}
        {company.baike_url && (
          <a href={company.baike_url} target="_blank" rel="noreferrer"
            className="flex items-center gap-1 text-blue-600 hover:underline">
            <ExternalLink className="w-3.5 h-3.5" /> 百度百科
          </a>
        )}
        {company.wikipedia_url && (
          <a href={company.wikipedia_url} target="_blank" rel="noreferrer"
            className="flex items-center gap-1 text-blue-600 hover:underline">
            <ExternalLink className="w-3.5 h-3.5" /> 维基百科
          </a>
        )}
      </div>

      {/* 评分明细 */}
      {company.score_breakdown && (
        <div className="border-t border-gray-100">
          <button onClick={() => setShowBreakdown(!showBreakdown)}
            className="w-full flex items-center justify-between px-6 py-3 text-sm text-gray-500 hover:bg-gray-50 transition-colors">
            <span>查看评分明细</span>
            {showBreakdown ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </button>
          {showBreakdown && (
            <div className="px-6 pb-5 space-y-3">
              {Object.entries(company.score_breakdown).map(([dim, data]) => (
                <div key={dim}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm text-gray-700">{dim}</span>
                    <span className="text-sm font-semibold text-gray-800">{data.score} / {data.max}</span>
                  </div>
                  <div className="w-full bg-gray-100 rounded-full h-1.5">
                    <div className="bg-slate-600 h-1.5 rounded-full transition-all"
                      style={{ width: `${(data.score / data.max) * 100}%` }} />
                  </div>
                  <p className="text-xs text-gray-400 mt-0.5">{data.detail}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* 数据来源 */}
      <div className="px-6 py-3 bg-gray-50 border-t border-gray-100">
        <p className="text-xs text-gray-400">
          数据来源：
          {company.source === "baidu_baike" && "百度百科"}
          {company.source === "wikidata" && "Wikipedia / Wikidata"}
          {company.source === "mixed" && "百度百科 + Wikidata"}
          {!company.source && "—"}
          {company.scraped_at && ` · 更新于 ${new Date(company.scraped_at).toLocaleString("zh-CN")}`}
        </p>
      </div>
    </div>
  );
}

function Fact({ icon, label, value }: { icon: React.ReactNode; label: string; value: string }) {
  return (
    <div className="bg-gray-50 rounded-xl p-3">
      <div className="flex items-center gap-1.5 mb-1">
        {icon}
        <span className="text-xs text-gray-500">{label}</span>
      </div>
      <p className="text-sm font-semibold text-gray-800 truncate" title={value}>{value}</p>
    </div>
  );
}
