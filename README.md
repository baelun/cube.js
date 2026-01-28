# Cube.js Data Engineering Demo

這個 repo 展示如何使用 Cube.js 作為 Semantic Layer，連接 ClickHouse 資料庫並提供統一的 API 給前端應用。

## 什麼是 Cube.js？

Cube.js 是一個開源的 headless BI 平台，在 Data Engineering 領域扮演 **Semantic Layer** 的角色：

- **統一資料模型**: 將資料庫 schema 抽象為 business-friendly 的 cubes (dimensions + measures)
- **查詢優化**: 自動產生高效 SQL，支援 pre-aggregations 加速查詢
- **快取層**: 內建 Cube Store 處理大量併發查詢
- **安全控制**: 透過 JWT 實現 row-level security 和 multi-tenancy
- **API 標準化**: 提供 REST/GraphQL API，前端無需直接寫 SQL

### 在 Data Stack 中的位置

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Data Lake  │────>│  Cube.js    │────>│  Frontend   │
│ (ClickHouse)│     │ (Semantic)  │     │ (Streamlit) │
└─────────────┘     └─────────────┘     └─────────────┘
                          │
                    ┌─────┴─────┐
                    │ Cube Store│
                    │  (Cache)  │
                    └───────────┘
```

## Repo 結構

```
.
├── Docker/
│   └── docker-compose.yml    # Cube.js 服務部署配置
└── streamlit-demo/           # 前端 Demo 應用
    ├── app.py                # Streamlit 數據探索工具
    ├── pyjwt-token-auth.py   # JWT 測試工具
    └── cube/
        ├── conf/cube.js      # Cube.js 配置
        └── model/            # TPC-H data models
```

## 快速開始

### 1. 啟動 Cube.js 服務

```bash
cd Docker
docker-compose up -d
```

服務說明：
| 服務 | Port | 說明 |
|------|------|------|
| cube_api | 4000 | Cube.js API + Playground |
| cube_refresh_worker | - | 背景 pre-aggregation 更新 |
| cubestore | 3030 | 快取與 pre-aggregation 儲存 |

### 2. 配置 ClickHouse 連線

修改 `docker-compose.yml` 中的環境變數：

```yaml
CUBEJS_DB_TYPE: clickhouse
CUBEJS_DB_HOST: your-clickhouse-host
CUBEJS_DB_PORT: 8123
CUBEJS_DB_NAME: default
CUBEJS_DB_USER: your-user
CUBEJS_DB_PASS: your-password
```

### 3. 掛載 Model 檔案

確保 volume 正確掛載：

```yaml
volumes:
  - ./cube/conf/model:/cube/conf/model
  - ./cube/conf/cube.js:/cube/conf/cube.js
```

### 4. 存取 Playground

開啟 http://localhost:4000 進入 Cube.js Playground，可以：
- 瀏覽 data models
- 測試查詢
- 檢視產生的 SQL

## 注意事項

### Docker Compose 部署

1. **網路配置**: 如果 ClickHouse 在同一 docker network，使用 container name 作為 host
2. **Volume 權限**: 確保 model 目錄有讀取權限
3. **Secret 管理**: 生產環境請使用 docker secrets 或環境變數檔案，不要 hardcode

### Cube Store

- 開發環境可使用單一 worker 模式
- 生產環境建議配置 S3/MinIO 作為 remote storage
- Pre-aggregation 資料會儲存在 `/cube/data`

### JWT 認證

- `CUBEJS_API_SECRET` 必須與前端產生 token 的 secret 一致
- Token payload 中的欄位可在 `cube.js` 的 `securityContext` 中存取
- 支援 row-level security 和 multi-tenant 架構

## Demo 說明

詳見 [streamlit-demo/README.md](./streamlit-demo/README.md)

展示內容：
- Streamlit 前端整合
- JWT 認證流程
- Row-level security 實作
- TPC-H schema 的 Cube models

## 相關資源

- [Cube.js 官方文件](https://cube.dev/docs)
- [TPC-H Benchmark](http://www.tpc.org/tpch/)
- [ClickHouse 文件](https://clickhouse.com/docs)
