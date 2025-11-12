from datetime import datetime


def today_str():
    return datetime.now().strftime("%Y-%m-%d")


def validate_date_str(date_str):
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except Exception:
        return False


def safe_float(value, default=0.0):
    try:
        return float(value)
    except Exception:
        return default