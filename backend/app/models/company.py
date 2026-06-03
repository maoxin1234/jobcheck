from datetime import datetime
from sqlalchemy import String, Integer, Float, DateTime, Text, JSON, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class Company(Base):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    full_name: Mapped[str | None] = mapped_column(String(500))
    data_found: Mapped[bool] = mapped_column(Boolean, default=False)

    # 公司画像（主源：百度百科，补充：Wikidata）
    description: Mapped[str | None] = mapped_column(Text)
    industry: Mapped[str | None] = mapped_column(String(200))
    headquarters: Mapped[str | None] = mapped_column(String(200))
    established_date: Mapped[str | None] = mapped_column(String(50))
    employee_count: Mapped[str | None] = mapped_column(String(50))
    founders: Mapped[list | None] = mapped_column(JSON)
    parent_company: Mapped[str | None] = mapped_column(String(200))
    legal_form: Mapped[str | None] = mapped_column(String(100))
    official_website: Mapped[str | None] = mapped_column(String(300))
    wikipedia_url: Mapped[str | None] = mapped_column(String(300))
    baike_url: Mapped[str | None] = mapped_column(String(300))

    # 百度百科独有字段（工商口径）
    legal_person: Mapped[str | None] = mapped_column(String(100))
    business_scope: Mapped[str | None] = mapped_column(Text)
    english_name: Mapped[str | None] = mapped_column(String(200))
    funding_round: Mapped[str | None] = mapped_column(String(50))

    # 数据来源标识：baidu_baike / wikidata / mixed
    source: Mapped[str | None] = mapped_column(String(30))

    # 资本层级（主源：百度百科）
    is_listed: Mapped[bool] = mapped_column(Boolean, default=False)
    stock_exchange: Mapped[str | None] = mapped_column(String(100))
    stock_code: Mapped[str | None] = mapped_column(String(50))

    # 评分
    health_score: Mapped[float | None] = mapped_column(Float)
    score_breakdown: Mapped[dict | None] = mapped_column(JSON)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    scraped_at: Mapped[datetime | None] = mapped_column(DateTime)
