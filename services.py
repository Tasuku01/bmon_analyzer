import requests
import streamlit as st
import gspread
from google.oauth2.service_account import Credentials
from configs import SCOPES, SPREADSHEET_KEY, WORKSHEET_NAME

##########################
# スプレッドシート 接続
##########################
@st.cache_resource
def get_worksheet():
    # Google スプレッドシートに接続して worksheet を返す
    credentials = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"],
        scopes=SCOPES
    )
    gc = gspread.authorize(credentials)
    
    return gc.open_by_key(SPREADSHEET_KEY).worksheet(WORKSHEET_NAME)

# スプレッドシートのIdのカラムに自動採番する関数
def get_next_id(df):
    if df.empty:
        return 1
    existing_ids = set(int(x) for x in df["Id"])
    i = 1
    while i in existing_ids:
        i += 1
    return i

# discordの受講記録のチャンネルに登録内容を投稿する関数
def post_to_discord(record: dict) -> bool:
    webhook_url = st.secrets.get("DISCORD_WEBHOOK_URL")
    
    if not webhook_url:
        print("Discord Webhook URL が設定されていません")
        return False
    
    # チャンネルに投稿する時のフォーマット
    message = f"""\
==========================
日付: {record["Date"]}
スタジオ: {record["Studio"]}
時間: {record["Time"]}
パフォーマー: {record["Performer"]}
プログラム: {record["Program"]}
難易度: {record["Level"]}
強度: {record["Intensity"]}
==========================
"""

    payload = {"content": message}
    
    try:
        res = requests.post(webhook_url, json=payload, timeout=5)
        res.raise_for_status()
        return True
    except Exception as e:
        print(f"Discord送信エラー: {e}")
        return False