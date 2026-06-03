# JobCheck — 求职企业健康度查询

面向求职者的企业信息聚合平台，查公司画像、上市状态、规模年限与健康评分。

![JobCheck 首页](docs/screenshot-home.png)

## 快速启动

### 前置条件
- Python 3.11 或 3.12
- Node.js 18+

**不需要 Docker，不需要数据库安装**，数据直接存在本地 `backend/jobcheck.db`（SQLite 文件）。

### 一键启动（Windows）
```powershell
cd jobcheck
.\start.ps1
```

脚本会自动：建虚拟环境 → 装依赖 → 安装 Playwright Chromium → 启动后端和前端。

### 手动启动

**后端**
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m playwright install chromium
uvicorn app.main:app --reload --port 8000
```

**前端**
```powershell
cd frontend
npm install
npm run dev
```

访问 http://localhost:3000

## 项目结构

```
jobcheck/
├── backend/
│   ├── jobcheck.db           ← 运行后自动生成（SQLite）
│   └── app/
│       ├── api/              # FastAPI 路由
│       ├── core/             # 配置、数据库、评分算法、爬虫编排
│       ├── models/           # SQLAlchemy 模型
│       └── scrapers/         # 爬虫（Boss直聘、企查查）
└── frontend/
    └── src/
        ├── app/              # Next.js App Router
        ├── components/       # UI 组件
        └── lib/              # API 客户端、类型定义
```

## 数据来源

经实测，Boss直聘 / 企查查 / Bing / DuckDuckGo 对自动化访问均有强反爬（验证码 / 空白页 / 405），
免费抓取不可行。本项目改用**官方开放接口**：

- **Wikipedia REST API** — 公司简介
- **Wikidata API** — 结构化字段（成立时间、总部、行业、创始人、员工数、母公司、上市状态、股票代码）

这两个接口零反爬、稳定可复现。代价是：**岗位/薪资/融资明细/舆情**等数据拿不到
（它们只存在于强反爬的招聘和商查平台），如需这些维度，需接入第三方付费 API（爱企查 / 企查查开放平台 / 招聘平台 API）。

## 评分维度

| 维度 | 满分 | 数据来源 |
|------|------|---------|
| 信息可信度 | 30 | 是否被权威百科收录 + 资料完整度 |
| 经营年限 | 25 | Wikidata 成立时间 |
| 资本层级 | 25 | Wikidata 上市状态 / 证券交易所 |
| 企业规模 | 20 | Wikidata 员工数 |

## API

| 接口 | 说明 |
|------|------|
| `GET /api/company/search?q=字节跳动` | 搜索公司（自动查询并评分） |
| `GET /api/company/{id}` | 获取公司详情 |
| `GET /api/companies/recent` | 最近查询列表 |
| `GET /docs` | Swagger 文档 |

## 后端自测

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python test_e2e.py   # 跑字节/美团/腾讯/不存在公司，打印评分明细
```

## 注意事项

- 查询结果缓存 6 小时，重复查同一家公司不重复请求
- 仅调用官方开放 API，合规、无需绕过反爬
- 评分仅基于公开画像数据，是求职参考，不构成对企业的最终判断
