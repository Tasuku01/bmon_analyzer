import pandas as pd
import streamlit as st
from UI_parts import render_header, render_footer
from services import get_worksheet
from analysis import load_and_analyze

##########################
# スプレッドシート 読み込み
##########################
@st.cache_resource
def load_worksheet():
    return get_worksheet()

worksheet = load_worksheet()

# スプレッドシートから全データ取得
records = worksheet.get_all_records()

# 空データの場合は空のDataFrameを作る
if records:
    df_raw = pd.DataFrame(records)
    # 列名を標準化（前後スペース削除、全角→半角など必要に応じて）
    df_raw.columns = [col.strip() for col in df_raw.columns]
else:
    df_raw = pd.DataFrame(columns=["Id", "Date", "Studio", "Time", "Performer", "Program", "Level", "Intensity"]) 

# 記録一覧（最新順）で表示したいカラム（元スプレッドシート）
DISPLAY_COLUMNS = ["Id", "Date", "Studio", "Time", "Performer", "Program", "Level", "Intensity"]

##########################
# 分析（analysis.py に委譲）
##########################
data = load_and_analyze(df_raw)

df = data["df"]
monthly_counts = data["monthly_counts"]
total_by_year = data["total_by_year"]
latest_month = data["latest_month"]

# ========== 画面UI ==========
render_header()

st.write("トレーニング記録を確認しましょう。")
st.markdown("### 📊 概要情報")

if df.empty or latest_month is None:
    st.warning("データがありません。")
    render_footer()
    st.stop()

col1, col2, col3 = st.columns(3)

# 最新月の受講回数 / 年数 / 総受講回数の表示
with col1:
    st.metric(label=f"最新月（{latest_month['Year']}年/{latest_month['Month']}月）の受講回数", value=f"{int(latest_month['Count'])} 回")
with col2:
    st.metric(label="年数", value=f"{len(total_by_year)} 年分")
with col3:
    total_sum = total_by_year["Count"].sum()
    st.metric(label="総受講回数", value=f"{int(total_sum)} 回")
    
st.subheader("記録一覧（最新順）")

st.dataframe(df.sort_values("Date_dt", ascending=False).loc[:, DISPLAY_COLUMNS])

render_footer()