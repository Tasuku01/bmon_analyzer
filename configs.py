import streamlit as st

##########################
# スプレッドシート API設定
##########################

#スコープ設定
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

# スプレッドシートID（変更しない）
SPREADSHEET_KEY = st.secrets["SPREADSHEET_KEY"]

# シート名
WORKSHEET_NAME = "record_list"


#################################
# page_1　登録フォーム 選択肢定義
#################################
studios = ["GINZA", "OMOTESANDO", "EBISU", "SHINJUKU", "IKEBUKURO", "UMEDA", "NAGOYA"]
times = ["07:00-07:45", "08:15-09:10", "09:50-10:45", "11:25-12:20", "12:50-13:45",
         "14:15-15:10", "15:40-16:35", "17:05-18:00", "18:30-19:25", "19:55-20:50", "21:20-22:15"]
performers = ["ACE", "JELLENA", "KAORI", "KATE", "Lilly", "RAMI", "YUUHI", "SATSUKI", "TOA", "other"]
performers_shinjuku = ["DIO", "IRU", "KALN", "KAREN", "Kenny", "LINQ", "Lilly", "Seri", "YUUHI", "Zero", "other"]
programs = ["MIX1", "MIX2", "MIX3", "MIX4", "MIX5", "MIX0","k-pop", "k-pop2", "k-pop3", "k-pop4", "EDM1", "EDM2", "EDM0", "HARD", "HOUSE1", "Ad live", "Lite", "other"]
levels = ["★" * i for i in range(6)]
intensities = levels