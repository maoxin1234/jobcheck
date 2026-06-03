"""
百度百科公司信息爬虫（主数据源）
使用 BaikeLemmaCardApi 开放 JSON 接口，覆盖中文公司工商口径字段。
法定代表人、经营范围、公司性质等百度独有字段优先采用。
"""
import re
import asyncio
from typing import Any
import httpx
from bs4 import BeautifulSoup

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"

API = "https://baike.baidu.com/api/openapi/BaikeLemmaCardApi"

# 百度百科 infobox 字段映射
FIELD_MAP: dict[str, str] = {
    "m16_nameC":              "full_name",
    "m16_foreignName":        "english_name",
    "m16_industry":           "industry",
    "m16_t":                  "established_date",
    "m16_place":              "headquarters",
    "m16_scope":              "business_scope",
    "m16_level":              "legal_form",
    "m16_legalRepresentative": "legal_person",
}

# 手机号正则
PHONE_RE = re.compile(r"1[3-9]\d[-\s]?\d{4}[-\s]?\d{4}")


def _clean(raw: str) -> str:
    """去掉 <sup> 引用角标、保留 <a> 内文字"""
    soup = BeautifulSoup(raw, "lxml")
    for sup in soup.find_all("sup"):
        sup.decompose()
    text = soup.get_text().strip()
    text = re.sub(r"\[\d+\]", "", text)
    # 抹掉电话号码（避免隐私信息）
    text = PHONE_RE.sub("****", text)
    return text.strip()


def _extract_stock(abstract: str) -> tuple[bool, str | None, str | None]:
    """从简介提取股票代码 -> (是否上市, 交易所, 代码)"""
    m = re.search(r"股票代[码碼][：: ]*\s*([0-9]{4,6})\.?\s*(HK|SH|SZ|SS|港|沪|深)?", abstract)
    if not m:
        m2 = re.search(r"\b(\d{5,6})\.(HK|SS|SZ|SH)\b", abstract)
        if m2:
            ex_map = {"HK": "港交所", "SS": "上交所", "SH": "上交所", "SZ": "深交所"}
            return True, ex_map.get(m2.group(2)), m2.group(1)
        return False, None, None
    code = m.group(1)
    ex_raw = m.group(2) or ""
    ex_map = {
        "HK": "港交所", "港": "港交所",
        "SH": "上交所", "SS": "上交所", "沪": "上交所",
        "SZ": "深交所", "深": "深交所",
    }
    return True, ex_map.get(ex_raw), code


def _extract_funding(abstract: str) -> str | None:
    """从简介提取最高融资轮次"""
    rounds = re.findall(
        r"(天使轮|种子轮|Pre-?[A-E]\+?轮|[A-E]\+?轮|战略融资|IPO|上市)",
        abstract,
    )
    if not rounds:
        return None
    order = [
        "种子轮", "天使轮", "Pre-A轮", "A轮", "A+轮",
        "Pre-B轮", "B轮", "B+轮", "C轮", "C+轮", "D轮", "E轮",
        "战略融资", "IPO", "上市",
    ]
    best, best_idx = None, -1
    for r in rounds:
        norm = r.replace("-", "").replace("Pre", "Pre-")
        if norm in order and order.index(norm) > best_idx:
            best, best_idx = norm, order.index(norm)
    return best


async def fetch_baike_profile(company_name: str) -> dict[str, Any]:
    """
    百度百科公司信息查询（主数据源）
    返回字段：data_found, description, full_name, industry, headquarters,
             established_date, legal_form, business_scope, legal_person,
             is_listed, stock_exchange, stock_code, funding_round, wikipedia_url
    """
    result: dict[str, Any] = {"data_found": False}
    params = {
        "scope": 103,
        "format": "json",
        "appid": 379020,
        "bk_key": company_name,
        "bk_length": 600,
    }
    async with httpx.AsyncClient(
        timeout=20,
        follow_redirects=True,
        headers={"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9"},
    ) as c:
        try:
            r = await c.get(API, params=params)
            data = r.json()
        except Exception as e:
            print(f"[百度百科] 请求/解析失败: {e}")
            return result

        if data.get("errno") or not data.get("abstract"):
            return result

        result["data_found"] = True

        abstract = _clean(data.get("abstract", ""))
        result["description"] = abstract
        result["baike_url"] = data.get("url")

        # 解析 infobox 字段
        for item in data.get("card", []):
            key = item.get("key")
            field = FIELD_MAP.get(key)
            if not field:
                continue
            vals = item.get("value") or []
            if not vals:
                continue
            cleaned = _clean(vals[0]) if isinstance(vals[0], str) else str(vals[0])
            if cleaned:
                result[field] = cleaned

        # 上市 / 股票代码
        is_listed, exchange, code = _extract_stock(abstract)
        result["is_listed"] = is_listed
        if exchange:
            result["stock_exchange"] = exchange
        if code:
            result["stock_code"] = code

        # 融资轮次
        funding = _extract_funding(abstract)
        if funding:
            result["funding_round"] = funding

    return result
