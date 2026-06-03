"""
企业健康度评分算法
主数据源：百度百科，补充数据源：Wikidata
总分 100：信息可信度 + 经营年限 + 资本层级 + 企业规模
"""
import re
from datetime import datetime
from typing import Any


def score_company(data: dict[str, Any]) -> tuple[float, dict[str, Any]]:
    breakdown: dict[str, Any] = {}
    total = 0.0

    cred, cred_d = _score_credibility(data)
    breakdown["信息可信度"] = {"score": cred, "max": 30, "detail": cred_d}
    total += cred

    age, age_d = _score_age(data.get("established_date"))
    breakdown["经营年限"] = {"score": age, "max": 25, "detail": age_d}
    total += age

    cap, cap_d = _score_capital(data.get("is_listed"), data.get("stock_exchange"))
    breakdown["资本层级"] = {"score": cap, "max": 25, "detail": cap_d}
    total += cap

    size, size_d = _score_size(data.get("employee_count"))
    breakdown["企业规模"] = {"score": size, "max": 20, "detail": size_d}
    total += size

    return round(total, 1), breakdown


def _score_credibility(data: dict[str, Any]) -> tuple[float, str]:
    if not data.get("data_found"):
        return 7.0, "百科未收录（可能为小微/新公司，求职需谨慎核实）"
    score = 16.0
    filled = sum(1 for f in
                 ["description", "headquarters", "industry", "founders", "official_website"]
                 if data.get(f))
    score += filled * 2.8
    return round(min(30, score), 1), f"百科已收录，{filled}/5 项关键资料完整"


def _score_age(established: str | None) -> tuple[float, str]:
    if not established:
        return 12.0, "成立时间未知"
    m = re.search(r"(\d{4})", established)
    if not m:
        return 12.0, "成立时间未知"
    years = datetime.now().year - int(m.group(1))
    if years >= 15:
        return 25.0, f"成立 {years} 年，经营成熟稳定"
    if years >= 8:
        return 21.0, f"成立 {years} 年，发展期"
    if years >= 4:
        return 17.0, f"成立 {years} 年"
    if years >= 2:
        return 12.0, f"成立 {years} 年，较年轻"
    return 7.0, "成立不足 2 年，初创阶段需谨慎"


def _score_capital(is_listed: bool | None, exchange: str | None) -> tuple[float, str]:
    if is_listed:
        ex = f"（{exchange}）" if exchange else ""
        return 25.0, f"已上市{ex}，财务公开透明度高"
    return 14.0, "未检索到上市记录（未上市或信息有限）"


def _score_size(employee_count: str | None) -> tuple[float, str]:
    if not employee_count:
        return 11.0, "员工规模未知"
    m = re.search(r"[\d,]+", str(employee_count).replace(",", ""))
    if not m:
        return 11.0, "员工规模未知"
    n = int(re.sub(r"\D", "", m.group()))
    if n >= 10000:
        return 20.0, f"约 {n:,} 名员工，大型企业"
    if n >= 1000:
        return 17.0, f"约 {n:,} 名员工，中大型企业"
    if n >= 100:
        return 14.0, f"约 {n:,} 名员工，中型企业"
    return 10.0, f"约 {n:,} 名员工，小型企业"


def get_score_label(score: float) -> tuple[str, str]:
    if score >= 80:
        return "优质", "green"
    if score >= 65:
        return "良好", "blue"
    if score >= 50:
        return "一般", "yellow"
    if score >= 35:
        return "谨慎", "orange"
    return "信息不足", "red"
