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
