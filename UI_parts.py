import streamlit as st

# ========== 各ページ共通ヘッダー・フッター ==========
# トップページのヘッダー
def render_top_header():
    st.subheader("🥊&nbsp;b-mon分析アプリ")

# トップページ以外のヘッダー
def render_header():
    st.subheader("🥊&nbsp;b-mon分析アプリ")
    st.write("※ページの切り替えは左上の[ >> ]")

# フッター
def render_footer():
    st.divider()
    st.caption("© 2025 b-mon analyzer")