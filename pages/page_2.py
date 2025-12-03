import pandas as pd
import streamlit as st
import gspread
from google.oauth2.service_account import Credentials

##########################
# スプレッドシート 読み込み
##########################

# スコープ設定
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

# streamlit の secrets から読み込み
credentials = Credentials.from_service_account_info(
    st.secrets["gcp_service_account"],
    scopes=SCOPES
)

gc = gspread.authorize(credentials)
SPREADSHEET_KEY = "1utBbmZARc4NW84Kl5bC8afWeIxt0g4rC3jbQJniLH28"
worksheet = gc.open_by_key(SPREADSHEET_KEY).worksheet("record_list")

# スプレッドシートから全データ取得
records = worksheet.get_all_records()

# 空データの場合は空のDataFrameを作る
if not records:
    df = pd.DataFrame(columns=["Id", "Date", "Studio", "Time", "Performer", "Program", "Level", "Intensity"])
else:
    df = pd.DataFrame(records)
    # 列名を標準化（前後スペース削除、全角→半角など必要に応じて）
    df.columns = [col.strip() for col in df.columns]


if df.empty:
    st.warning("データがありません。")
    st.stop()

# Date と Time を文字列として保持
df["Date"] = df["Date"].astype(str)
df["Time"] = df["Time"].astype(str)

# 年・月の集計は内部用（一覧表示には含めない）

# 月別の受講回数集計
monthly_counts = (
    df.groupby([df["Date"].str.slice(0, 4).astype(int).rename("Year"),
                df["Date"].str.slice(5, 7).astype(int).rename("Month")])
    ["Id"].count()
    .reset_index(name="Count")
)
# 年別総受講回数
total_by_year = monthly_counts.groupby("Year")["Count"].sum().reset_index()
# 最新月の情報
latest_row = monthly_counts.iloc[-1]
latest_month = {
    "Year": int(latest_row["Year"]),
    "Month": int(latest_row["Month"]),
    "Count": int(latest_row["Count"])
}

st.write("トレーニング記録を確認しましょう。")
st.markdown("### 📊 概要情報")
col1, col2, col3 = st.columns(3)

# データが0件、または統計情報が無い場合は早期表示
if df is None or df.empty or latest_month is None or total_by_year is None or total_by_year.empty:
    st.warning("データがありません。")
else:
    # 最新月の受講回数 / 年数 / 総受講回数の表示
    with col1:
        st.metric(label=f"最新月（{latest_month['Year']}年/{latest_month['Month']}月）の受講回数", value=f"{int(latest_month['Count'])} 回")
    with col2:
        st.metric(label="年数", value=f"{len(total_by_year)} 年分")
    with col3:
        total_sum = total_by_year["Count"].sum()
        st.metric(label="総受講回数", value=f"{int(total_sum)} 回")

st.subheader("記録一覧（最新順）")

# データが0件の場合
if df.empty:
    st.warning("データがありません。")
else:
    try:
        st.dataframe(df.sort_values("Date", ascending=False))
    except Exception:
        st.dataframe(df)
    
st.divider()
st.caption("© 2025 b-mon Analyzer")