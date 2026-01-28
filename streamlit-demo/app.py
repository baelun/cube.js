import streamlit as st
import requests
import pandas as pd
import jwt
from datetime import datetime, date, timedelta

# --- 1. 配置區 ---
CUBE_API_URL = "http://localhost:4000/cubejs-api/v1/load"
CUBEJS_API_SECRET = "supersecret"

def get_token():
    payload = {
        "user_id": "89",
        "company": "company_A",
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(hours=24)
    }
    return jwt.encode(payload, CUBEJS_API_SECRET, algorithm="HS256")

# --- 2. 頁面標題 ---
st.set_page_config(layout="wide") # 使用寬版介面
st.title("🚀 Cube.js 數據探索工具")
st.caption("View: total_revenue_per_customer | 數據工程師開發版")

# --- 3. 頁面內控制面板 (三欄式佈局) ---
col1, col2, col3 = st.columns(3)

with col1:
    measure_display = st.selectbox(
        "選擇衡量指標",
        ["總金額 (Total Price)", "總數量 (Total Quantity)"]
    )
    measure_map = {
        "總金額 (Total Price)": "total_revenue_per_customer.o_totalprice",
        "總數量 (Total Quantity)": "total_revenue_per_customer.totalQuantity"
    }
    selected_measure = measure_map[measure_display]

with col2:
    granularity = st.selectbox(
        "選擇時間顆粒度",
        ["day", "week", "month", "year", None],
        format_func=lambda x: "不分組 (None)" if x is None else x.capitalize()
    )

with col3:
    chart_type = st.radio(
        "呈現方式",
        ["Table", "Bar Chart", "Area Chart"],
        horizontal=True
    )

# --- 4. 日期範圍選擇 ---
st.write("---")
d_col1, d_col2 = st.columns(2)
with d_col1:
    start_date = st.date_input("開始年份", min_value = date(1992, 1, 1))
with d_col2:
    end_date = st.date_input("結束日期", date.today())

# --- 5. 建立 Cube 查詢 ---
# 我們將日期轉換為 Cube 接受的字串格式 [YYYY-MM-DD, YYYY-MM-DD]
date_range = [start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d")]

inner_query = {
    "measures": [selected_measure],
    "timeDimensions": [
        {
            "dimension": "total_revenue_per_customer.lineitem_commitdate",
            "dateRange": [start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d")]
        }
    ]
}
if granularity:
    # 1. 如果有選顆粒度：專注看「時間趨勢」
    inner_query["timeDimensions"][0]["granularity"] = granularity
    inner_query["dimensions"] = []  # 移除客戶維度，避免數據被切太細
    inner_query["order"] = {"total_revenue_per_customer.lineitem_commitdate": "asc"}
else:
    # 2. 如果沒選顆粒度：專注看「客戶分布」
    inner_query["dimensions"] = ["total_revenue_per_customer.customer_c_custkey"]
    inner_query["order"] = {selected_measure: "desc"} # 按金額排序

cube_query = {"query": inner_query}
# --- 6. 執行查詢與呈現 ---
if st.button('🚀 更新 Dashboard數據', use_container_width=True):
    token = get_token()
    headers = {"Authorization": token}
    
    with st.spinner('正在從 Cube 彙整數據...'):
        response = requests.post(CUBE_API_URL, json=cube_query, headers=headers)

        
        if response.status_code == 200:
            data = response.json()
            if "data" in data and data["data"]:
                df = pd.DataFrame(data["data"])
                
                # --- 動態繪圖邏輯 ---
                # 自動識別 X 軸欄位 (時間或客戶)
                time_columns = [c for c in df.columns if 'date' in c.lower()]
                # 2. 找出指標欄位
                metric_column = selected_measure
                # 3. 找出客戶欄位
                customer_column = "total_revenue_per_customer.customer_c_custkey"
                # 清理顯示名稱



                # 排序 (若是時間軸則需轉換格式排序)
                if granularity and time_columns:
                    # 如果有選顆粒度，X 軸就是那個時間欄位
                    x_axis_name = time_columns[0]
                    # 轉成日期型態並排序，避免 X 軸亂跳
                    df[x_axis_name] = pd.to_datetime(df[x_axis_name])
                    
                    temp_df = df.groupby(x_axis_name)[metric_column].sum().reset_index()
                    temp_df.columns = ["Label", "Value"]

                    df = df.sort_values(by=x_axis_name)
                else:
                    # 沒選顆粒度，X 軸就是客戶 Key
                    x_axis_name = customer_column

                plot_df = pd.DataFrame({
                    "Label": df[x_axis_name],
                    "Value": df[metric_column]
                })
                # 根據選擇的 Chart Type 渲染
                if granularity == 'year':
                    plot_df["Label"] = plot_df["Label"].dt.strftime('%Y')
                elif granularity == 'month':
                    plot_df["Label"] = plot_df["Label"].dt.strftime('%Y-%m')
                else:
                    plot_df["Label"] = plot_df["Label"].dt.strftime('%Y-%m-%d')
                # --- 渲染圖表 ---
                st.subheader(f"📊 數據分析: {measure_display}")
                if chart_type == "Table":
                    st.dataframe(plot_df, use_container_width=True)
                elif chart_type == "Bar Chart":
                    st.bar_chart(plot_df.set_index("Label"))
                elif chart_type == "Area Chart":
                    st.area_chart(data=plot_df, x="Label", y="Value")
                else:
                    st.warning("此範圍內無數據。")

# --- 7. Debug 資訊 (選用) ---
with st.expander("查看發送給 Cube 的 JSON 查詢 (Debug)"):
    st.json(cube_query)