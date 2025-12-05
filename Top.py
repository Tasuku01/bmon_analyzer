import streamlit as st

# ページ設定
st.set_page_config(
    page_title="b-mon分析アプリ",  # タイトル
    page_icon="🥊",   # アイコン（絵文字）
    layout="centered",   # レイアウト
    initial_sidebar_state="expanded"  # サイドバーの初期状態
)

# トップ画面
st.subheader("🥊&nbsp;b-mon分析アプリ")
st.write("これはb-monsterの記録を可視化するアプリです。")
st.write("受講結果を登録して自分の受講傾向を分析しましょう。")
st.write("ページ構成は以下のようになっています。")
st.divider()
st.write("Top : トップページ（このページ）")
st.write("page 1 : 登録・編集・削除画面のページ")
st.write("page 2 : 記録一覧の表示ページ")
st.write("page 3 : 受講傾向の分析結果の表示ページ")
st.divider()
st.subheader("更新履歴")
st.write("2025.12.01&emsp;公開しました。")
st.write("2025.12.03&emsp;登録した記録が保存されない不具合を修正しました。")
st.divider()
st.caption("© 2025 b-mon Analyzer")