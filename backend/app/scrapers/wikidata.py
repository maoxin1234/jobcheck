"""
Wikipedia + Wikidata 公司画像爬虫
官方 REST/API 接口，无反爬，稳定可靠
"""
import asyncio
from typing import Any
import httpx

UA = "JobCheck/1.0 (educational job-seeker project; contact: dev@jobcheck.local)"

# 关注的 Wikidata 属性
PROPS = {
    "P571": "established_date",   # 成立时间
    "P159": "headquarters",       # 总部
    "P1128": "employee_count",    # 员工数
    "P452": "industry",           # 行业
    "P749": "parent_company",     # 母公司
    "P112": "founders",           # 创始人
    "P856": "official_website",   # 官网
    "P1454": "legal_form",        # 法律形式
    "P414": "stock_exchange",     # 证券交易所（上市信号）
    "P249": "stock_code",         # 股票代码
}

# 可多值的属性
MULTI_PROPS = {"P112"}


def _parse_time(val: dict) -> str | None:
    """+2016-05-03T00:00:00Z -> 2016-05-03"""
    t = val.get("time", "")
    if not t:
        return None
    t = t.lstrip("+")
    return t.split("T")[0]


async def fetch_wikidata_profile(company_name: str) -> dict[str, Any]:
    result: dict[str, Any] = {"data_found": False}

    async with httpx.AsyncClient(
        timeout=20, follow_redirects=True, headers={"User-Agent": UA}
    ) as c:
        # 1. 搜实体
        try:
            r = await c.get("https://www.wikidata.org/w/api.php", params={
                "action": "wbsearchentities", "search": company_name,
                "language": "zh", "format": "json", "limit": 5,
            })
            hits = r.json().get("search", [])
        except Exception as e:
            print(f"[Wikidata] 搜索失败: {e}")
            return result

        if not hits:
            return result

        # 选最匹配的（优先描述里含"公司/企业/科技"的）
        qid = hits[0]["id"]
        for h in hits:
            desc = (h.get("description") or "").lower()
            if any(k in desc for k in ["公司", "企业", "company", "corporation", "科技", "technology"]):
                qid = h["id"]
                break

        result["data_found"] = True
        result["wikidata_id"] = qid
        result["wikidata_description"] = hits[0].get("description")
        # 暴露候选标签（用于跨源回查百度全称）
        result["aliases"] = [h.get("label") for h in hits if h.get("label")]

        # 2. 拿 claims
        try:
            r = await c.get("https://www.wikidata.org/w/api.php", params={
                "action": "wbgetentities", "ids": qid,
                "format": "json", "props": "claims",
            })
            claims = r.json()["entities"][qid]["claims"]
        except Exception as e:
            print(f"[Wikidata] 取实体失败: {e}")
            claims = {}

        # 收集需要解析 label 的 entity-id
        ref_ids: set[str] = set()
        raw: dict[str, Any] = {}

        for pid, field in PROPS.items():
            if pid not in claims:
                continue
            snaks = claims[pid]
            values = []
            for snak in snaks:
                dv = snak["mainsnak"].get("datavalue", {})
                v = dv.get("value")
                if v is None:
                    continue
                if isinstance(v, dict) and v.get("entity-type") == "item":
                    ref_ids.add(v["id"])
                    values.append(("ref", v["id"]))
                elif isinstance(v, dict) and "time" in v:
                    values.append(("time", _parse_time(v)))
                elif isinstance(v, dict) and "amount" in v:
                    values.append(("num", v["amount"].lstrip("+")))
                else:
                    values.append(("str", v))
            raw[field] = values if pid in MULTI_PROPS else values[:1]

        # 3. 批量解析 entity-id -> 中文 label
        labels: dict[str, str] = {}
        if ref_ids:
            try:
                ids_param = "|".join(list(ref_ids)[:50])
                r = await c.get("https://www.wikidata.org/w/api.php", params={
                    "action": "wbgetentities", "ids": ids_param,
                    "format": "json", "props": "labels", "languages": "zh|en",
                })
                ents = r.json().get("entities", {})
                for eid, ent in ents.items():
                    lbls = ent.get("labels", {})
                    labels[eid] = (
                        lbls.get("zh", {}).get("value")
                        or lbls.get("en", {}).get("value")
                        or eid
                    )
            except Exception as e:
                print(f"[Wikidata] label 解析失败: {e}")

        # 4. 组装
        def resolve(values):
            out = []
            for kind, v in values:
                if kind == "ref":
                    out.append(labels.get(v, v))
                else:
                    out.append(v)
            return out

        for field, values in raw.items():
            resolved = resolve(values)
            if not resolved:
                continue
            if field == "founders":
                result["founders"] = resolved
            else:
                result[field] = resolved[0]

        # 上市判断：有证券交易所或股票代码即视为已上市
        result["is_listed"] = bool(
            result.get("stock_exchange") or result.get("stock_code")
        )

        # 5. Wikipedia 摘要
        try:
            r = await c.get(
                f"https://zh.wikipedia.org/api/rest_v1/page/summary/{company_name}"
            )
            if r.status_code == 200:
                d = r.json()
                result["description"] = d.get("extract")
                result["wikipedia_url"] = d.get("content_urls", {}).get(
                    "desktop", {}
                ).get("page")
        except Exception:
            pass

    return result
