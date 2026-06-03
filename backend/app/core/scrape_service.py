"""
爬虫编排服务
数据源优先级：百度百科（主）→ Wikidata（补充）
并发抓取 → 合并 → 评分 → 入库
"""
import asyncio
from datetime import datetime
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.company import Company
from app.scrapers.baike import fetch_baike_profile
from app.scrapers.wikidata import fetch_wikidata_profile
from app.core.scorer import score_company

CACHE_HOURS = 6


def _merge_profiles(baike: dict, wd: dict) -> dict[str, Any]:
    """
    合并百度百科（主） + Wikidata（补充）
    百度百科字段优先；百度未收录的字段从 Wikidata 补充。
    """
    merged: dict[str, Any] = {}

    # 数据标识
    has_b, has_w = baike.get("data_found"), wd.get("data_found")
    merged["data_found"] = has_b or has_w or False
    if has_b and has_w:
        merged["source"] = "mixed"
    elif has_b:
        merged["source"] = "baidu_baike"
    elif has_w:
        merged["source"] = "wikidata"
    else:
        merged["source"] = None

    # 百度优先字段（wikipedia_url 只来自 Wikidata，不再被百度链接覆盖）
    _baike_first = [
        "description", "full_name", "industry", "headquarters",
        "established_date", "legal_form", "is_listed",
        "stock_exchange", "stock_code",
    ]
    for f in _baike_first:
        merged[f] = baike.get(f) or wd.get(f)

    # 链接字段分别保留
    merged["wikipedia_url"] = wd.get("wikipedia_url")
    merged["baike_url"] = baike.get("baike_url")

    # Wikidata 独有字段（百度百科不提供）
    _wd_only = ["employee_count", "founders", "parent_company", "official_website"]
    for f in _wd_only:
        merged[f] = wd.get(f)

    # 百度独有字段
    _baike_only = ["business_scope", "legal_person", "funding_round", "english_name"]
    for f in _baike_only:
        merged[f] = baike.get(f)

    return merged


async def fetch_and_save(company_name: str, db: AsyncSession) -> Company:
    # 缓存检查
    result = await db.execute(select(Company).where(Company.name == company_name))
    existing = result.scalar_one_or_none()
    if existing and existing.scraped_at:
        age_hours = (datetime.utcnow() - existing.scraped_at).total_seconds() / 3600
        if age_hours < CACHE_HOURS:
            return existing

    # 并发抓取：百度百科 + Wikidata
    baike_profile, wd_profile = await asyncio.gather(
        fetch_baike_profile(company_name),
        fetch_wikidata_profile(company_name),
    )

    # 两阶段补救：百度简称 miss 时，
    # 用 Wikidata 候选别名 + 常见公司后缀变体，逐个回查百度
    if not baike_profile.get("data_found"):
        aliases = (wd_profile.get("aliases") if isinstance(wd_profile, dict) else None) or []
        candidates = []
        # 候选 1：Wikidata 别名
        for a in aliases:
            if a and a != company_name:
                candidates.append(a)
        # 候选 2：常见公司后缀（最多再尝试 2 个）
        for suffix in ["有限公司", "科技有限公司"]:
            candidates.append(f"{company_name}{suffix}")
        # 逐个尝试，最多 3 次
        for cand in candidates[:3]:
            retry = await fetch_baike_profile(cand)
            if retry.get("data_found"):
                baike_profile = retry
                break

    merged = _merge_profiles(baike_profile, wd_profile)

    health_score, score_breakdown = score_company(merged)

    company = existing or Company(name=company_name)
    if not existing:
        db.add(company)

    # 入库映射
    company.full_name = merged.get("full_name") or company_name
    company.data_found = merged.get("data_found", False)
    company.description = merged.get("description")
    company.industry = merged.get("industry")
    company.headquarters = merged.get("headquarters")
    company.established_date = merged.get("established_date")
    company.employee_count = merged.get("employee_count")
    company.founders = merged.get("founders")
    company.parent_company = merged.get("parent_company")
    company.legal_form = merged.get("legal_form")
    company.official_website = merged.get("official_website")
    company.wikipedia_url = merged.get("wikipedia_url")
    company.baike_url = merged.get("baike_url")
    company.legal_person = merged.get("legal_person")
    company.business_scope = merged.get("business_scope")
    company.english_name = merged.get("english_name")
    company.funding_round = merged.get("funding_round")
    company.source = merged.get("source")
    company.is_listed = merged.get("is_listed", False)
    company.stock_exchange = merged.get("stock_exchange")
    company.stock_code = merged.get("stock_code")
    company.health_score = health_score
    company.score_breakdown = score_breakdown
    company.scraped_at = datetime.utcnow()

    await db.commit()
    await db.refresh(company)
    return company
