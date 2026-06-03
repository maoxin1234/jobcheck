from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from datetime import datetime

from app.core.database import get_db
from app.core.scrape_service import fetch_and_save
from app.core.scorer import get_score_label
from app.models.company import Company
from app.api.history import record_search

router = APIRouter(prefix="/api", tags=["company"])


class CompanyOut(BaseModel):
    id: int
    name: str
    full_name: str | None
    data_found: bool
    description: str | None
    industry: str | None
    headquarters: str | None
    established_date: str | None
    employee_count: str | None
    founders: list | None
    parent_company: str | None
    legal_form: str | None
    official_website: str | None
    wikipedia_url: str | None
    baike_url: str | None
    legal_person: str | None
    business_scope: str | None
    english_name: str | None
    funding_round: str | None
    source: str | None
    is_listed: bool
    stock_exchange: str | None
    stock_code: str | None
    health_score: float | None
    score_breakdown: dict | None
    score_label: str | None
    score_color: str | None
    scraped_at: datetime | None

    class Config:
        from_attributes = True


def company_to_out(c: Company) -> CompanyOut:
    label, color = get_score_label(c.health_score or 0)
    return CompanyOut(
        id=c.id, name=c.name, full_name=c.full_name, data_found=c.data_found,
        description=c.description, industry=c.industry, headquarters=c.headquarters,
        established_date=c.established_date, employee_count=c.employee_count,
        founders=c.founders, parent_company=c.parent_company, legal_form=c.legal_form,
        official_website=c.official_website, wikipedia_url=c.wikipedia_url,
        baike_url=c.baike_url, legal_person=c.legal_person,
        business_scope=c.business_scope, english_name=c.english_name,
        funding_round=c.funding_round, source=c.source,
        is_listed=c.is_listed, stock_exchange=c.stock_exchange, stock_code=c.stock_code,
        health_score=c.health_score,
        score_breakdown=c.score_breakdown, score_label=label, score_color=color,
        scraped_at=c.scraped_at,
    )


@router.get("/company/search")
async def search_company(q: str, db: AsyncSession = Depends(get_db)) -> CompanyOut:
    if not q or len(q.strip()) < 2:
        raise HTTPException(400, "请输入至少2个字符")
    query = q.strip()
    company = await fetch_and_save(query, db)
    # 记录查询历史（数据写入不影响响应）
    try:
        await record_search(query, company.id, db)
    except Exception as e:
        print(f"[history] 写入失败: {e}")
    return company_to_out(company)


@router.get("/company/{company_id}")
async def get_company(company_id: int, db: AsyncSession = Depends(get_db)) -> CompanyOut:
    result = await db.execute(select(Company).where(Company.id == company_id))
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(404, "公司不存在")
    return company_to_out(company)


