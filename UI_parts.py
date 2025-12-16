import streamlit as st

# ========== 各ページ共通ヘッダー・フッター ==========
def render_header():
    st.subheader("🥊&nbsp;b-mon分析アプリ")
    
def render_footer():
    st.divider()
    st.caption("© 2025 b-mon Analyzer")