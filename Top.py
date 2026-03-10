import streamlit as st
from UI_parts import render_top_header, render_footer

# ========== ページ基本設定 ==========
st.set_page_config(
    page_title="b-mon分析アプリ",  # タイトル
    page_icon="🥊",   # アイコン（絵文字）
    layout="centered",   # レイアウト
    initial_sidebar_state="expanded"  # サイドバーの初期状態
)

# ========== ページ一覧 ==========
PAGES_INFO = [
    ("Top", "トップページ（このページ）"),
    ("page 1", "登録・編集・削除画面のページ"),
    ("page 2", "記録一覧の表示ページ"),
    ("page 3", "受講傾向の分析結果の表示ページ")
]

# ========== 更新履歴 ==========
UPDATE_HISTORY = [
    ("2026.03.10", "page 3のヒートマップを微調整しました。"),
    ("2025.12.23", "登録内容が Discord に通知されるようになりました。"),
    ("2025.12.16", "page 3 のレイアウトを変更しました。"),
    ("2025.12.03", "登録した記録が保存されない不具合を修正しました。"),
    ("2025.12.01", "公開しました。"),
]

# ========== 画面UI ==========
render_top_header()
st.write("これはb-monsterの記録を可視化するアプリです。")
st.write("受講結果を登録して自分の受講傾向を分析しましょう。")
st.write("ページ構成は以下のようになっています。")
#st.write("左上の [ >> ] でページの切り替え画面が現れます。")
st.divider()

for page, desc in PAGES_INFO:
    st.write(f"{page} : {desc}")
st.write("※左上の [ >> ] でページの切り替え画面が現れます。")
    
st.divider()
st.subheader("更新履歴")

for date, msg in UPDATE_HISTORY:
    st.write(f"{date}&emsp;{msg}")

render_footer()