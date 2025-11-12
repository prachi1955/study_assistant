from datetime import datetime, timedelta
from statistics import mean
import database


def total_hours():
    rows = database.fetch_all_sessions(order_desc=False)
    return sum(r["hours"] for r in rows)


def avg_last_n_days(n=7):
    cutoff = datetime.now() - timedelta(days=n - 1)
    daily = {r["date"]: 0.0 for r in database.fetch_hours_by_date()}
    for r in database.fetch_all_sessions(order_desc=False):
        d = datetime.strptime(r["date"], "%Y-%m-%d")
        if d >= cutoff:
            daily.setdefault(r["date"], 0.0)
            daily[r["date"]] += r["hours"]
    values = list(daily.values()) if daily else []
    return round(mean(values), 2) if values else 0.0


def subject_summary():
    return database.fetch_hours_by_subject()


def current_streak():
    rows = database.fetch_hours_by_date()
    if not rows:
        return 0
    dates_set = {r["date"] for r in rows}
    streak = 0
    today = datetime.now().date()
    cursor_day = today
    while True:
        if cursor_day.strftime("%Y-%m-%d") in dates_set:
            streak += 1
            cursor_day -= timedelta(days=1)
        else:
            break
    return streak


def generate_tips():
    tips = []
    avg7 = avg_last_n_days(7)
    t_hours = total_hours()
    streak = current_streak()
    if avg7 == 0:
        tips.append("You haven't logged study hours this week — try a 30-min session today.")
    elif avg7 < 1:
        tips.append("Aim for at least 1 hour/day this week.")
    elif avg7 < 2:
        tips.append("Good start — target 2 hours/day.")
    elif avg7 >= 3:
        tips.append("Excellent consistency! Keep going.")
    if streak >= 7:
        tips.append(f"Amazing streak of {streak} days — reward yourself!")
    elif streak >= 3:
        tips.append(f"Nice {streak}-day streak — keep it up!")
        subjects = subject_summary()
    if subjects:
        top = subjects[0]
        if top["total_hours"] < 5:
            tips.append(f"Try to spend more time on {top['subject']}.")
        else:
            tips.append(f"You're spending the most time on {top['subject']} — great focus!")
    tips.append(f"Total recorded hours: {round(t_hours,2)}")
    return tips