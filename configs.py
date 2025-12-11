import streamlit as st
import gspread
from google.oauth2.service_account import Credentials

##########################
# スプレッドシート API設定
##########################

#スコープ設定
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

# スプレッドシートID（変更しない）
SPREADSHEET_KEY = "1utBbmZARc4NW84Kl5bC8afWeIxt0g4rC3jbQJniLH28"

# シート名
WORKSHEET_NAME = "record_list"

##########################
# スプレッドシート 接続
##########################
def get_worksheet():
    # streamlit secretsからサービスアカウント情報取得
    credentials = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"],
        scopes=SCOPES
    )
    gc = gspread.authorize(credentials)
    
    return gc.open_by_key(SPREADSHEET_KEY).worksheet(WORKSHEET_NAME)

#################################
# page_1　登録フォーム 選択肢定義
#################################
studios = ["GINZA", "OMOTESANDO", "EBISU", "SHINJUKU", "IKEBUKURO", "UMEDA", "NAGOYA"]
times = ["07:00-07:45", "08:15-09:10", "09:50-10:45", "11:25-12:20", "12:50-13:45",
         "14:15-15:10", "15:40-16:35", "17:05-18:00", "18:30-19:25", "19:55-20:50", "21:20-22:15"]
performers = ["ACE", "JELLENA", "KAORI", "KATE", "Lilly", "RAMI", "YUUHI", "SATSUKI", "TOA", "other"]
performers_shinjuku = ["DIO", "IRU", "KALN", "Kenny", "Seri", "Zero", "other"]
programs = ["MIX1", "MIX2", "MIX3", "MIX4", "MIX5", "MIX0","k-pop", "k-pop2", "k-pop3", "k-pop4", "EDM1", "EDM2", "EDM0", "HARD", "HOUSE1", "Ad live", "Lite", "other"]
levels = ["★" * i for i in range(6)]
intensities = levels

