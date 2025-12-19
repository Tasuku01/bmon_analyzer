import pandas as pd
from utils import classify_time_period

def load_and_analyze(df: pd.DataFrame) -> dict:
    #スプレッドシート から取得した DataFrame を受け取り、分析用データをまとめて返す
    if df.empty:
        return {
            "df": df,
            "monthly_counts": pd.DataFrame(),
            "total_by_year": pd.DataFrame(),
            "latest_month": None,
            "heatmap_data": pd.DataFrame(),
            "performer_counts": pd.DataFrame(),
        }

    # 日付を変換
    df = df.copy()
    
    df["Date_dt"] = pd.to_datetime(df["Date"], errors="coerce")
    # 欠損値除外
    df = df.dropna(subset=["Date_dt"])

    # Time 列から「開始時刻」部分だけを抽出
    df["StartTime"] = df["Time"].astype(str).str.split("-").str[0]
    # 時刻のみを取り出す (例: 07:00:00)
    df["StartTime"] = pd.to_datetime(df["StartTime"], format="%H:%M", errors="coerce").dt.time
    
    # ここからは分析用カラム(記録一覧には表示しない)
    # 年・月・を追加
    df["Year"] = df["Date_dt"].dt.year
    df["Month"] = df["Date_dt"].dt.month

    # 曜日列を追加（.str[:3]で先頭から3文字だけ表示  例: Mon, Tue）
    df["Weekday"] = df["Date_dt"].dt.day_name().str[:3]

    # 時間帯(TimePeriod)列を追加（Morning, Afternoon, Eveningを表示）
    df["TimePeriod"] = df["StartTime"].apply(classify_time_period)

    # 月別の受講回数を集計
    monthly_counts = df.groupby(["Year", "Month"]).size().reset_index(name="Count").sort_values(["Year", "Month"])
    
    # monthly_counts が 1件以上あれば 最新月の受講回数を集計
    latest_month = monthly_counts.iloc[-1] if not monthly_counts.empty else None
        
    # 年間の総受講回数を集計
    total_by_year = monthly_counts.groupby("Year")["Count"].sum().reset_index()

    # パフォーマー別の受講回数を集計
    performer_counts = df["Performer"].value_counts().reset_index()
    
    # 可視化のための縦軸(Count)と横軸(Performer)を定義
    performer_counts.columns = ["Performer", "Count"]

    # 可視化のための曜日を定義
    weekday_order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun",]

    # 可視化のための時間帯を定義(N.Aは不明を表す)
    time_order = ["Morning", "Afternoon", "Evening", "N.A"]

    # ヒートマップ（曜日 × 時間帯）の集計
    heatmap_data = pd.crosstab(df["TimePeriod"], df["Weekday"]).reindex(
        index=time_order, columns=weekday_order, fill_value=0
    )
    
    return {
        "df": df,
        "monthly_counts": monthly_counts,
        "total_by_year": total_by_year,
        "latest_month": latest_month,
        "heatmap_data": heatmap_data,
        "performer_counts": performer_counts,
    }
