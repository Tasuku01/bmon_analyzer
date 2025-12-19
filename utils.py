# Time列の値を(朝・昼・夜)に変換する関数
def classify_time_period(t):
    if not hasattr(t, "hour"):
        return "N.A"
    
    hour = t.hour
    if 6 <= hour < 12:
        return "Morning"
    elif 12 <= hour < 17:
        return "Afternoon"
    elif 17 <= hour < 23:
        return "Evening"
    else:
        return "N.A"