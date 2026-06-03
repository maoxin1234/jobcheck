from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from pydantic import BaseModel

from app.core.database import get_db
from app.core.scorer import get_score_label
from app.models.company import Company
from app.models.history import SearchHistory

router = APIRouter(prefix="/api/history", tags=["history"])


class HistoryItem(BaseModel):
    id: int
    query: str
    searched_at: datetime
    company_id: int | None
    full_name: str | None
    industry: str | None
    health_score: float | None
    score_label: str | None
    score_color: str | None

    class Config:
        from_attributes = True


@router.get("")
async def list_history(
    limit: int = 50, db: AsyncSession = Depends(get_db)
) -> list[HistoryItem]:
    """列出最近的查询历史（按时间倒序）。同一 query 只保留最近一次。"""
    result = await db.execute(
        select(SearchHistory)
        .order_by(SearchHistory.searched_at.desc())
        .limit(limit * 3)   # 取多一些再去重
    )
    items = result.scalars().all()

    # 按 query 去重，保留每个 query 的最新一条
    seen: set[str] = set()
    unique: list[SearchHistory] = []
    for it in items:
        if it.query in seen:
            continue
        seen.add(it.query)
        unique.append(it)
        if len(unique) >= limit:
            break

    # 批量取关联公司
    company_ids = {it.company_id for it in unique if it.company_id}
    companies: dict[int, Company] = {}
    if company_ids:
        rs = await db.execute(select(Company).where(Company.id.in_(company_ids)))
        for c in rs.scalars().all():
            companies[c.id] = c

    out: list[HistoryItem] = []
    for it in unique:
        c = companies.get(it.company_id) if it.company_id else None
        label, color = (None, None)
        if c and c.health_score is not None:
            label, color = get_score_label(c.health_score)
        out.append(HistoryItem(
            id=it.id,
            query=it.query,
            searched_at=it.searched_at,
            company_id=it.company_id,
            full_name=c.full_name if c else None,
            industry=c.industry if c else None,
            health_score=c.health_score if c else None,
            score_label=label,
            score_color=color,
        ))
    return out


@router.delete("")
async def clear_history(db: AsyncSession = Depends(get_db)) -> dict:
    """清空所有查询历史（不删除已缓存的公司数据）"""
    result = await db.execute(delete(SearchHistory))
    await db.commit()
    return {"deleted": result.rowcount, "message": "查询历史已清空"}


@router.delete("/{history_id}")
async def delete_one(history_id: int, db: AsyncSession = Depends(get_db)) -> dict:
    """删除单条查询历史"""
    result = await db.execute(
        delete(SearchHistory).where(SearchHistory.id == history_id)
    )
    await db.commit()
    if result.rowcount == 0:
        raise HTTPException(404, "记录不存在")
    return {"deleted": 1}


async def record_search(query: str, company_id: int | None, db: AsyncSession) -> None:
    """供 company.search 调用，写入一条历史记录"""
    db.add(SearchHistory(
        query=query,
        company_id=company_id,
        searched_at=datetime.utcnow(),
    ))
    await db.commit()
