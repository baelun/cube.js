# Streamlit + Cube.js Demo

使用 Streamlit 作為前端，透過 Cube.js API 查詢 ClickHouse 中的 TPC-H 資料集。

---

## 測試目的

這個 Demo 用於驗證以下場景：

### 1. Cube.js 作為 Semantic Layer 的可行性
- 前端應用是否能透過標準 REST API 查詢資料，無需直接寫 SQL
- Cube.js 的 data model 能否正確映射 ClickHouse 中的 TPC-H schema

### 2. JWT 認證與 Row-Level Security
- 驗證 JWT token 能否正確傳遞 user context 到 Cube.js
- 測試 `queryRewrite` 機制是否能根據 `user_id` 自動過濾資料
- 確認不同使用者只能存取自己的資料 (multi-tenant 隔離)

### 3. 前端整合體驗
- Streamlit 與 Cube.js API 的整合流程
- 動態查詢參數 (時間顆粒度、指標選擇) 的實作方式
- 資料視覺化呈現

---

## 實作內容

### 目錄結構

```
streamlit-demo/
├── app.py                 # Streamlit 主程式
├── pyjwt-token-auth.py    # JWT Token 產生工具
└── cube/
    ├── conf/
    │   └── cube.js        # Cube.js 配置 (queryRewrite, 權限控制)
    └── model/             # Cube data models (TPC-H schema)
        ├── lineitem.yml
        ├── orders.yml
        ├── customer.yml
        ├── part.yml
        ├── supplier.yml
        ├── partsupp.yml
        ├── nation.yml
        └── region.yml
```

### 功能說明

#### app.py - 數據探索工具

| 功能 | 說明 |
|------|------|
| 指標選擇 | 總金額 (Total Price) / 總數量 (Total Quantity) |
| 時間顆粒度 | Day / Week / Month / Year / None (不分組) |
| 圖表類型 | Table / Bar Chart / Area Chart |
| 日期範圍 | 自訂起訖日期篩選 |
| Debug 面板 | 展開查看發送給 Cube.js 的 JSON query |

**查詢邏輯：**
- 有選顆粒度 → 顯示時間趨勢，X 軸為時間
- 無選顆粒度 → 顯示客戶分布，X 軸為客戶 ID

#### pyjwt-token-auth.py - JWT 產生工具

獨立的 token 產生腳本，用於測試不同 user context：

```python
payload = {
    "user_id": "01",        # 對應 customer.c_custkey
    "tenant_id": "company_A",
    "iat": datetime.now(),
    "exp": datetime.now() + timedelta(hours=24)
}
```

### JWT 認證機制

#### 流程說明

```
┌──────────┐    1. 產生 JWT     ┌──────────┐
│ Frontend │ ─────────────────> │  Token   │
│(Streamlit)│                   │ (HS256)  │
└──────────┘                    └────┬─────┘
      │                              │
      │  2. Authorization Header     │
      ▼                              ▼
┌──────────┐    3. 驗證 & 解析   ┌──────────┐
│ Cube.js  │ <───────────────── │ Secret   │
│   API    │                    │(共用金鑰) │
└──────────┘                    └──────────┘
      │
      │  4. queryRewrite 注入 filter
      ▼
┌──────────┐
│ClickHouse│  WHERE c_custkey = '89'
└──────────┘
```

#### Token 產生 (Frontend)

```python
# app.py 中的 get_token()
payload = {
    "user_id": "89",
    "company": "company_A",
    "iat": datetime.utcnow(),
    "exp": datetime.utcnow() + timedelta(hours=24)
}
token = jwt.encode(payload, CUBEJS_API_SECRET, algorithm="HS256")
```

#### 權限控制 (Cube.js)

```javascript
// cube/conf/cube.js
module.exports = {
  queryRewrite: (query, { securityContext }) => {
    if (securityContext?.user_id) {
      query.filters.push({
        member: "customer.c_custkey",
        operator: "equals",
        values: [securityContext.user_id]
      });
    }
    return query;
  }
}
```

#### 測試 Row-Level Security

1. 修改 `pyjwt-token-auth.py` 中的 `user_id` 為不同值
2. 產生新 token：`python pyjwt-token-auth.py`
3. 使用該 token 呼叫 API，觀察回傳資料是否只包含該 user 的記錄

```bash
# 手動測試
TOKEN=$(python pyjwt-token-auth.py)

curl -X POST http://localhost:4000/cubejs-api/v1/load \
  -H "Authorization: $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": {
      "measures": ["lineitem.revenue"],
      "dimensions": ["customer.c_name"],
      "limit": 10
    }
  }'
```

### Cube Models

基於 TPC-H benchmark schema 建立的 data models：

| Cube | 資料表 | 說明 | 主要 Measures |
|------|--------|------|---------------|
| lineitem | lineitem | 訂單明細 | revenue, total_quantity, avg_price |
| orders | orders | 訂單主檔 | total_price, unique_customers |
| customer | customer | 客戶 | total_account_balance |
| part | part | 零件 | avg_retail_price, unique_brands |
| supplier | supplier | 供應商 | total_account_balance |
| partsupp | partsupp | 零件供應商 | total_value, avg_supply_cost |
| nation | nation | 國家 | count |
| region | region | 區域 | count |

#### 關聯圖

```
lineitem ─┬─> orders ──> customer ──> nation ──> region
          ├─> part
          └─> supplier ──> nation ──> region

partsupp ─┬─> part
          └─> supplier
```

---

## 啟動方式

### 前置條件

- Cube.js 服務已啟動 (見根目錄 README)
- ClickHouse 中已有 TPC-H 資料

### 安裝依賴

```bash
pip install streamlit requests pandas pyjwt
```

### 啟動 Streamlit

```bash
cd streamlit-demo
streamlit run app.py
```

預設開啟 http://localhost:8501

### 測試 JWT Token

```bash
# 產生 token
python pyjwt-token-auth.py

# 輸出範例
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```
