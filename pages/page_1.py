import streamlit as st
import pandas as pd
import datetime
import time
from UI_parts import render_header, render_footer
from configs import studios, times, performers, performers_shinjuku, programs, levels, intensities
from services import get_worksheet, get_next_id, post_to_discord

##########################
# スプレッドシート 読み込み
##########################
@st.cache_resource
def load_worksheet():
    return get_worksheet()

worksheet = load_worksheet()

# シート読み込み
if "df" not in st.session_state:
    records = worksheet.get_all_records()
    st.session_state.df = pd.DataFrame(records)

df = st.session_state.df

#######################
#　登録フォーム
#######################
render_header()

st.subheader("登録画面")
st.write("[ > ]を押すとフォームが現れます。")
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
        # 入力チェック
        if performer == "other" and not custom_performer:
            st.error("パフォーマーを入力してください。")
        elif program == "other" and not custom_program:
            st.error("プログラムを入力してください。")
        else:
            final_performer = custom_performer if performer == "other" else performer
            final_program = custom_program if program == "other" else program
            new_id = get_next_id(st.session_state.df)
            date = input_date.strftime("%Y/%m/%d")
            new_record = [new_id, date, studio, time_slot, final_performer, final_program, level, intensity]
            new_record = [str(v) for v in new_record]
            
            # Discord 投稿用の辞書dictを作成
            discord_record = {
                "Date": date,
                "Studio": studio,
                "Time": time_slot,
                "Performer": final_performer,
                "Program": final_program,
                "Level": level,
                "Intensity": intensity,
            }
            
            # スプレッドシート に登録
            worksheet.append_row(new_record)
            
            # 登録後に df を再取得して Id 重複を防ぐ
            records = worksheet.get_all_records()
            st.session_state.df = pd.DataFrame(records)
            
            # Discordに投稿
            discord_ok = post_to_discord(discord_record)
            
            if discord_ok:
                st.success("登録しました！")
                time.sleep(1)
                st.rerun()
            else:
                st.warning("登録しました（Discordに投稿失敗）")
                time.sleep(1)
                st.rerun()
                
st.divider()

#######################
#　編集・削除フォーム
#######################

st.subheader("編集・削除画面")
st.write("[ > ]を押すとフォームが現れます。")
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

    #  ID + Date の複合キーでレコード取得 
    target_df = df[(df["Date"] == selected_date) & (df["Id"] == selected_Id)]
    
    if target_df.empty:
        st.error("該当する記録が見つかりません。")
    else:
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
            records = worksheet.get_all_records()
            st.session_state.df = pd.DataFrame(records)
            
            st.success("保存しました！")
            time.sleep(1)
            st.rerun()
            
        ##################
        # 削除処理
        ##################    
        if delete_button:
            
            # スプレッドシートの該当レコードを削除
            worksheet.delete_rows(sheet_row)
            records = worksheet.get_all_records()
            st.session_state.df = pd.DataFrame(records)
            
            st.error("削除しました！")
            time.sleep(1)
            st.rerun()
        
render_footer()