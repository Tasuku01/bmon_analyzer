import streamlit as st
import pandas as pd
import datetime
import time
import gspread
from google.oauth2.service_account import Credentials

##########################
# スプレッドシート 読み込み
##########################

#スコープ設定
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

# streamlit の secretsから読み込み
credentials = Credentials.from_service_account_info(
    st.secrets["gcp_service_account"],
    scopes=SCOPES
)

gc = gspread.authorize(credentials)
# スプレッドシートID（変更しない）
SPREADSHEET_KEY = "1utBbmZARc4NW84Kl5bC8afWeIxt0g4rC3jbQJniLH28"
worksheet = gc.open_by_key(SPREADSHEET_KEY).worksheet("record_list")

# シート読み込み
if "df" not in st.session_state:
    records = worksheet.get_all_records()
    st.session_state.df = pd.DataFrame(records)

df = st.session_state.df

#######################
#　変数定義
#######################
studios = ["GINZA", "OMOTESANDO", "EBISU", "SHINJUKU", "IKEBUKURO", "UMEDA", "NAGOYA"]
times = ["07:00-07:45", "08:15-09:10", "09:50-10:45", "11:25-12:20", "12:50-13:45",
         "14:15-15:10", "15:40-16:35", "17:05-18:00", "18:30-19:25", "19:55-20:50", "21:20-22:15"]
performers = ["ACE", "JELLENA", "KAORI", "KATE", "Lilly", "RAMI", "YUUHI", "SATSUKI", "TOA", "other"]
performers_shinjuku = ["DIO", "IRU", "KALN", "Kenny", "Seri", "Zero", "other"]
programs = ["MIX1", "MIX2", "MIX3", "MIX4", "MIX5", "MIX0","k-pop", "k-pop2", "k-pop3", "k-pop4", "EDM1", "EDM2", "EDM0", "HARD", "HOUSE1", "Ad live", "Lite", "other"]
levels = ["★" * i for i in range(6)]
intensities = levels

# スプレッドシートのIdのカラムに自動採番する関数
def get_next_id(df):
    if df.empty:
        return 1
    existing_ids = set(int(x) for x in df["Id"])
    i = 1
    while i in existing_ids:
        i += 1
    return i

#######################
#　登録フォーム
#######################

st.subheader("登録画面")
with st.expander("登録フォーム", expanded=False):
    st.write("下記の事項を全て入力してください。")

    # 動的に動く部分
    input_date = st.date_input("受講日", value=datetime.date.today(), key="create_date")
    studio = st.selectbox("スタジオ", studios, index=2, key="create_studio")
    time_slot = st.selectbox("受講時間", times, key="create_time")

    if studio == "SHINJUKU":
        performer = st.selectbox("パフォーマー（選択肢に無い場合は other を選択）", performers_shinjuku, key="create_perf")
    else:
        performer = st.selectbox("パフォーマー（選択肢に無い場合は other を選択）", performers, key="create_perf2")

    # other 選択時に表示
    custom_performer = ""
    if performer == "other":
        custom_performer = st.text_input("パフォーマーを入力してください", key="create_custom_perf")

    program = st.selectbox("プログラム（選択肢に無い場合は other を選択）", programs, key="create_program")

    # other 選択時に表示
    custom_program = ""
    if program == "other":
        custom_program = st.text_input("プログラムを入力してください", key="create_custom_prog")

    level = st.selectbox("難易度（不明の場合は未入力でも可）", levels, key="create_level")
    intensity = st.selectbox("強度（不明の場合は未入力でも可）", intensities, key="create_intensity")

    # 登録ボタン
    with st.form("submit_form"):
        submit_button = st.form_submit_button("📝登録")
           
    # 登録処理後に記録を表示
    if submit_button:
        final_performer = custom_performer if performer == "other" else performer
        final_program = custom_program if program == "other" else program
        
        if performer == "other" and not custom_performer:
            st.error("パフォーマーを入力してください。")
            st.stop()
        
        if program == "other" and not custom_program:
            st.error("プログラムを入力してください。")
            st.stop()

        new_id = get_next_id(st.session_state.df)
        date = input_date.strftime("%Y/%m/%d")

        new_record = [new_id, date, studio, time_slot, final_performer, final_program, level, intensity]
        # pandas / numpy の型（int64, datetimeなど）をすべて str に変換
        new_record = [str(v) for v in new_record]
        
        # スプレッドシート に登録
        worksheet.append_row(new_record)
        
        # 登録後に df を再取得して Id 重複を防ぐ
        records = worksheet.get_all_records()
        st.session_state.df = pd.DataFrame(records)
        
        st.success("登録しました！")
        time.sleep(1)
        st.rerun()
     
st.divider()

#######################
#　編集・削除フォーム
#######################

st.subheader("編集・削除画面")
with st.expander("編集・削除フォーム", expanded=False):
    
    df = st.session_state.df
    
    if df.empty:
        st.info("登録されたデータがありません。")
        st.stop()
    
    # まずIDを選択
    Date_list = sorted(df["Date"].unique(), reverse=True)
    selected_date = st.selectbox("編集する 日付 を選んでください", Date_list, key="edit_select_date")

    # 選択されたIDのDate一覧だけ抽出
    Id_list = sorted(df[df["Date"] == selected_date]["Id"].unique(), reverse=True)
    selected_Id = st.selectbox("編集する Id を選んでください", Id_list, key="edit_select_id")

    # --- ID + Date の複合キーでレコード取得 ---
    target_df = df[(df["Date"] == selected_date) & (df["Id"] == selected_Id)]
    if target_df.empty:
        st.error("該当する記録が見つかりません。")
        st.stop()
    
    # 1件だけ取り出す
    target = target_df.iloc[0]
    sheet_row = int(target_df.index[0]) + 2

    st.write(f"### 編集中の記録：{selected_date} , Id：{selected_Id}")

    # --- 編集フォーム ---
    # 編集前の元データを初期値に設定する
    studio_index = studios.index(target["Studio"])
    time_index = times.index(target["Time"])

    new_date = st.date_input("受講日", pd.to_datetime(target["Date"]), key=f"edit_date_{selected_Id}")
    new_studio = st.selectbox("スタジオ", studios, index=studio_index, key=f"edit_studio_{selected_Id}")
    new_time = st.selectbox("受講時間", times, index=time_index, key=f"edit_time_{selected_Id}")
    new_performer = st.text_input("パフォーマー", target["Performer"], key=f"edit_perf_{selected_Id}")
    new_program = st.text_input("プログラム", target["Program"], key=f"edit_program_{selected_Id}")
    new_level = st.selectbox("難易度", levels, key=f"edit_level_{selected_Id}")
    new_intensity = st.selectbox("強度", intensities, key=f"edit_intensity_{selected_Id}")

    with st.form("save_form"):
        c1, c2 = st.columns([1, 1])
        save_button = c1.form_submit_button("💾保存")
        delete_button = c2.form_submit_button("❌削除")

    ##################
    # 保存処理
    ##################
    if save_button:
        # 該当行だけ更新
        updated_row = [selected_Id, new_date.strftime("%Y/%m/%d"), new_studio, new_time, new_performer, new_program, new_level, new_intensity,]
        updated_row = [str(v) for v in updated_row]
        
        # スプレッドシートの該当レコードを上書き
        worksheet.update(f"A{sheet_row}:H{sheet_row}", [updated_row])
        st.success("保存しました！")
        records = worksheet.get_all_records()
        st.session_state.df = pd.DataFrame(records)
        
        time.sleep(1)
        st.rerun()
        

    ##################
    # 削除処理
    ##################    
    if delete_button:
        
       # スプレッドシートの該当レコードを削除
        worksheet.delete_rows(int(sheet_row))
        st.error("削除しました！")
        records = worksheet.get_all_records()
        st.session_state.df = pd.DataFrame(records)

        time.sleep(1)
        st.rerun()
    
st.caption("© 2025 b-mon Analyzer")