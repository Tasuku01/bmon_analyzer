import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from UI_parts import render_header, render_footer
from services import get_worksheet
from analysis import load_and_analyze

##########################
# スプレッドシート 読み込み
##########################
@st.cache_resource
def load_worksheet():
    return get_worksheet()

worksheet = load_worksheet()

# スプレッドシートから全データ取得
records = worksheet.get_all_records()

# 空データの場合は空のDataFrameを作る
if records:
    df_raw = pd.DataFrame(records)
    # 列名を標準化（前後スペース削除、全角→半角など必要に応じて）
    df_raw.columns = [col.strip() for col in df_raw.columns]
else:
    df_raw = pd.DataFrame(columns=["Id", "Date", "Studio", "Time", "Performer", "Program", "Level", "Intensity"]) 

# ==========================
# 分析（analysis.py に委譲）
# ==========================
data = load_and_analyze(df_raw)

df = data["df"]
monthly_counts = data["monthly_counts"]
total_by_year = data["total_by_year"]
heatmap_data = data["heatmap_data"]
performer_counts = data["performer_counts"]
level_counts = data["level_counts"]
intensity_counts = data["intensity_counts"]
categories = data["categories"]

# ========== 画面UI ==========
render_header()

st.markdown("#### 📉 カテゴリ別の集計結果\nタブで項目を切り替えられます")

if (df.empty or 
    monthly_counts.empty or
    total_by_year.empty or
    heatmap_data.empty or
    performer_counts.empty
):
    st.warning("データがありません")
    render_footer()
    st.stop()

# ========== データ表示タブ ==========

tab1, tab2 = st.tabs([
    "📈 年別・月別の受講回数", 
    "📊 年別の総受講回数", 
])

# 余白調整用
st.write("")
st.write("")

tab3, tab4 = st.tabs([
    "🕒 曜日 × 時間帯の受講傾向",
    "🏋️ パフォーマー別の受講回数", 
])

(tab5,) = st.tabs([
    "難易度🎚️ と 強度💪 の分布",
    #"💪 強度の分布",
])

####################################################
# 年別・月別受講回数（折れ線グラフ）: tab1
####################################################
with tab1:
    # 折れ線グラフの表示サイズを定義
    fig, ax = plt.subplots(figsize=(6, 4))
    
    for year in sorted(monthly_counts["Year"].unique()):
        year_data = monthly_counts[monthly_counts["Year"] == year]
        ax.plot(year_data["Month"], year_data["Count"], marker="o", label=str(year))
        
    # 折れ線グラフのレイアウト設定(x軸:Month, y軸:Count 凡例有り)
    ax.set_xlabel("Month")
    ax.set_ylabel("Count")
    ax.set_xticks([i for i in range(1, 13)])
    ax.set_yticks([i for i in range(0, 21)])
    ax.legend(title="Year")
    ax.grid(True)
        
    # グラフのレイアウトを調整    
    plt.tight_layout()
                
    # 折れ線グラフを画面に表示
    st.pyplot(fig, use_container_width=False)

####################################################
# 年別の総受講回数（棒グラフ）: tab2
####################################################
with tab2:
    # 棒グラフの表示サイズを定義
    fig, ax = plt.subplots(figsize=(6, 4))
    
    # 棒グラフの作成(x軸:Year, y軸:Count)
    ax.bar(total_by_year["Year"].astype(str), total_by_year["Count"], edgecolor = "black")
    ax.set_xlabel("Year")
    ax.set_ylabel("Count")
    
    # 年別の総受講回数を棒グラフ上に数値で表示tab
    for i, v in enumerate(total_by_year["Count"]):
        ax.text(i, v + 0.3, str(v), ha="center")
    
    # グラフのレイアウトを調整    
    plt.tight_layout()
    
    # 棒グラフを画面に表示
    st.pyplot(fig, use_container_width=False)
    
####################################################
# 曜日 × 時間帯（ヒートマップ） : tab3
####################################################
with tab3:
    # ヒートマップの表示サイズを定義
    fig, ax = plt.subplots(figsize=(7, 3))
        
    # ヒートマップの描画(x軸:Day of Week, y軸:Time of Period)
    sns.heatmap(heatmap_data, annot=True, fmt="d", cmap="OrRd", cbar=True, linewidths=0.8, linecolor="lightgray", ax=ax)
    ax.set_xlabel("Day of Week")
    ax.set_ylabel("Time of Period")
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0)
    
    # グラフのレイアウトを調整 
    plt.tight_layout()
    
    # ヒートマップを画面に表示
    st.pyplot(fig, use_container_width=False)
    
    # 時間帯の区分
    st.caption("Morning の時間帯 :")
    st.caption("07:00-07:45&emsp;08:15-09:10&emsp;09:50-10:45&emsp;11:25-12:20")
    st.caption("Afternoon の時間帯 :")
    st.caption("12:50-13:45&emsp;14:15-15:10&emsp;15:40-16:35")
    st.caption("Evening  の時間帯 :")
    st.caption("17:05-18:00&emsp;18:30-19:25&emsp;19:55-20:50&emsp;21:20-22:15")
    
####################################################
# パフォーマー別受講回数（横棒グラフ）: tab4
####################################################
with tab4:
    st.write("トップ3を黄色で表示")
    
    # 受講回数の多い順に並べる
    sorted_df = performer_counts.sort_values("Count", ascending=True)
        
    # トップ3をゴールドで強調
    colors = ["gold" if i >= len(sorted_df) - 3 else "lightgray" for i in range(len(sorted_df))]

    # 横棒グラフの作成
    fig, ax = plt.subplots(figsize=(7,8))
    ax.barh(sorted_df["Performer"], sorted_df["Count"], color=colors, edgecolor="black")
    ax.set_xlabel("Count")
    ax.set_ylabel("Performer")
        
    # 件数ラベルを追加
    for i, v in enumerate(sorted_df["Count"]):
        ax.text(v + 0.3, i, str(v), va="center")
    
    # グラフのレイアウトを調整     
    plt.tight_layout()
    
    # 横棒グラフを画面に表示
    st.pyplot(fig, use_container_width=False)

####################################################
# 難易度・強度の分布(棒グラフ): tab5
####################################################
with tab5:
    
    x = np.arange(len(categories))
    
    # 棒の太さ
    width = 0.35
    
    # 棒グラフの作成
    fig, ax = plt.subplots(figsize=(5,4))
    ax.bar(x - width / 2, level_counts.values, width, label="Level", edgecolor="black")
    ax.bar(x + width / 2, intensity_counts.values, width, label="Intensity", edgecolor="black")
    
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.set_xlabel("Level and Intensity")
    ax.set_ylabel("Count")
    ax.legend()
    
    # 件数ラベルを追加
    for i in range(len(categories)):
        ax.text(x[i] - width / 2, level_counts.values[i] + 0.3, int(level_counts.values[i]), ha="center", fontsize=9)
        ax.text(x[i] + width / 2, intensity_counts.values[i] + 0.3, int(intensity_counts.values[i]), ha="center", fontsize=9)
    
    plt.tight_layout()
    st.pyplot(fig, use_container_width=False)
    
    # 時間帯の区分
    st.caption("※ N.A は 通常のプログラム以外のもの。Ad live やイベントプログラム等。")
        
render_footer()