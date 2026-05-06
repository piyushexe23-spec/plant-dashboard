from django.shortcuts import render
import requests
import pandas as pd
from datetime import datetime, timedelta
import json

def index(request):
    url = "https://opensheet.elk.sh/1YLzz1glk8di7DJBu2Ig5JgOyanD9bGzgIbw9DL0mB78/Sheet1"

    try:
        response = requests.get(url, timeout=5)
        data = response.json()

        # Convert to DataFrame
        df = pd.DataFrame(data)

        # Correct column names from JSON
        df = df.rename(columns={
            "Timestamp | ": "Timestamp",
            "Moisture %": "Moisture"
        })

        # Convert types
        df['Timestamp'] = pd.to_datetime(df['Timestamp'], errors='coerce')
        df['Moisture'] = pd.to_numeric(df['Moisture'], errors='coerce')

        # Drop empty rows
        df = df.dropna(subset=['Timestamp', 'Moisture'])

        # --- TODAY HOURLY DATA (for progress line chart) ---
        today = datetime.now().date()
        today_data = df[
            (df['Timestamp'].dt.date == today) & (df['Moisture'] > 0)
        ]

        if not today_data.empty:
            today_avg = round(today_data['Moisture'].mean(), 1)
            today_hourly = today_data.groupby(
                today_data['Timestamp'].dt.hour
            )['Moisture'].mean().round(1)
            
            all_hours = pd.Series(0.0, index=range(24))
            all_hours.update(today_hourly)
            
            today_hours = all_hours.index.tolist()
            today_values = all_hours.values.tolist()
        else:
            today_avg = 0
            today_hours = list(range(24))
            today_values = [0] * 24

        # --- Latest Data ---
        latest_moisture = int(df['Moisture'].iloc[-1])
        latest_time = df['Timestamp'].iloc[-1].strftime('%H:%M')

        # --- Monthly Average ---
        current_month = datetime.now().month
        monthly_data = df[df['Timestamp'].dt.month == current_month]
        monthly_avg = round(monthly_data['Moisture'].mean(), 1) if not monthly_data.empty else 0

        # --- Plant Health Score ---
        total_readings = len(df)
        healthy_readings = int(((df['Moisture'] >= 30) & (df['Moisture'] <= 80)).sum())
        health_score = round((healthy_readings / total_readings) * 100) if total_readings > 0 else 0

        # --- TODAY PLANT HEALTH (includes 0s for dryness) ---
        today_all = df[df['Timestamp'].dt.date == today]

        if not today_all.empty:
            today_health_val = round(today_all['Moisture'].mean(), 1)
        else:
            today_health_val = 0

        if today_health_val == 0:
            health_label = "No Data"
            health_color = "secondary"
        elif today_health_val <= 30:
            health_label = "Dry / Bad"
            health_color = "danger"
        elif today_health_val <= 70:
            health_label = "Healthy"
            health_color = "success"
        else:
            health_label = "Overwatered"
            health_color = "primary"

        # --- Chart 4: Daily Average Moisture (Last 7 days) ---
        df_sorted = df.copy()
        df_sorted = df_sorted.sort_values('Timestamp')

        # ✅ FIX 1: Filter to last 7 days only
        seven_days_ago = pd.Timestamp(today - timedelta(days=7))
        df_sorted = df_sorted[df_sorted['Timestamp'] >= seven_days_ago]

        daily_avg = df_sorted.groupby(
            df_sorted['Timestamp'].dt.date
        )['Moisture'].mean().round(1)

        chart4_dates = [d.strftime('%b %d') for d in daily_avg.index.tolist()]
        chart4_values = daily_avg.values.tolist()

        chart4_colors = []
        for val in chart4_values:
            if val <= 30:
                chart4_colors.append('#ff4d4f')
            elif val <= 70:
                chart4_colors.append('#02c27a')
            else:
                chart4_colors.append('#0d6efd')

        chart4_dates_json = json.dumps(chart4_dates)
        chart4_values_json = json.dumps(chart4_values)
        chart4_colors_json = json.dumps(chart4_colors)

        # --- Soil Status ---
        if latest_moisture < 30:
            status = "Dry"
        elif latest_moisture > 80:
            status = "Overwatered"
        else:
            status = "Healthy"

        # --- Alerts ---
        total_alerts = int((df['Moisture'] < 30).sum())


    # --- NEW: Option A + C Stats ---

        # 1. Days Monitored
        days_monitored = df['Timestamp'].dt.date.nunique()

        # 2. Last Watered (last time moisture >= 30)
        watered_df = df[df['Moisture'] >= 30]
        if not watered_df.empty:
            last_watered = watered_df['Timestamp'].max().strftime('%b %d, %H:%M')
        else:
            last_watered = "Never"

        # 3. Dry Streak (consecutive days from today going back where avg < 30)
        daily_avg_all = df.groupby(df['Timestamp'].dt.date)['Moisture'].mean()
        sorted_dates = sorted(daily_avg_all.index, reverse=True)
        dry_streak = 0
        for d in sorted_dates:
            if daily_avg_all[d] < 30:
                dry_streak += 1
            else:
                break

        # 4. Trend (compare last 3 days avg vs previous 3 days avg)
        sorted_days = sorted(daily_avg_all.index, reverse=True)
        if len(sorted_days) >= 6:
            recent_avg = sum([daily_avg_all[d] for d in sorted_days[:3]]) / 3
            older_avg  = sum([daily_avg_all[d] for d in sorted_days[3:6]]) / 3
            if recent_avg > older_avg + 2:
                trend = "Rising"
                trend_icon = "trending_up"
                trend_color = "success"
            elif recent_avg < older_avg - 2:
                trend = "Falling"
                trend_icon = "trending_down"
                trend_color = "danger"
            else:
                trend = "Stable"
                trend_icon = "trending_flat"
                trend_color = "warning"
        elif len(sorted_days) >= 2:
            if daily_avg_all[sorted_days[0]] > daily_avg_all[sorted_days[1]]:
                trend = "Rising"
                trend_icon = "trending_up"
                trend_color = "success"
            elif daily_avg_all[sorted_days[0]] < daily_avg_all[sorted_days[1]]:
                trend = "Falling"
                trend_icon = "trending_down"
                trend_color = "danger"
            else:
                trend = "Stable"
                trend_icon = "trending_flat"
                trend_color = "warning"
        else:
            trend = "No Data"
            trend_icon = "trending_flat"
            trend_color = "secondary"

        # 5. Best Day this week (highest daily avg)
        if not daily_avg_all.empty:
            best_day = daily_avg_all.idxmax().strftime('%b %d')
            best_day_val = round(daily_avg_all.max(), 1)
        else:
            best_day = "N/A"
            best_day_val = 0

        # 6. Worst Day this week (lowest daily avg, excluding 0-only days)
        non_zero_daily = daily_avg_all[daily_avg_all > 0]
        if not non_zero_daily.empty:
            worst_day = non_zero_daily.idxmin().strftime('%b %d')
            worst_day_val = round(non_zero_daily.min(), 1)
        else:
            worst_day = "N/A"
            worst_day_val = 0

    except Exception as e:
        print(f"Error: {e}")
        dates, moisture_averages = [], []
        latest_moisture, latest_time = 0, "Error"
        monthly_avg, status, total_alerts = 0, "Error", 0
        today_avg = 0
        today_hours = list(range(24))
        today_values = [0] * 24
        total_readings = 0
        health_score = 0
        today_health_val = 0
        health_label = "No Data"
        health_color = "secondary"
        chart4_dates = []                        # ✅ FIX 2: added for length count
        chart4_dates_json = json.dumps([])
        chart4_values_json = json.dumps([])
        chart4_colors_json = json.dumps([])
        days_monitored = 0
        last_watered = "Never"
        dry_streak = 0
        trend = "No Data"
        trend_icon = "trending_flat"
        trend_color = "secondary"
        best_day = "N/A"
        best_day_val = 0
        worst_day = "N/A"
        worst_day_val = 0

    context = {
        'latest_moisture': latest_moisture,
        'latest_time': latest_time,
        'monthly_avg': monthly_avg,
        'status': status,
        'total_alerts': total_alerts,
        'today_avg': today_avg,
        'today_hours': today_hours,
        'today_values': today_values,
        'total_readings': total_readings,
        'health_score': health_score,
        'today_health_val': today_health_val,
        'health_label': health_label,
        'health_color': health_color,
        'chart4_dates': chart4_dates,            # ✅ FIX 2: added for length count in HTML
        'chart4_dates_json': chart4_dates_json,
        'chart4_values_json': chart4_values_json,
        'chart4_colors_json': chart4_colors_json,
        'days_monitored': days_monitored,
        'last_watered': last_watered,
        'dry_streak': dry_streak,
        'trend': trend,
        'trend_icon': trend_icon,
        'trend_color': trend_color,
        'best_day': best_day,
        'best_day_val': best_day_val,
        'worst_day': worst_day,
        'worst_day_val': worst_day_val,
    }

    return render(request, 'index.html', context)