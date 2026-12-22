from datetime import date, timedelta, datetime

def is_recent_listing(item):
    """Tarihi doğrulanabilen son 3 günlük sonuçları kabul eder."""
    page_age = item.get("page_age")

    if not page_age:
        return False

    try:
        listing_date = datetime.fromisoformat(
            page_age.replace("Z", "+00:00")
        ).date()
    except (ValueError, TypeError):
        try:
            listing_date = date.fromisoformat(str(page_age)[:10])
        except (ValueError, TypeError):
            return False

    today = date.today()
    three_days_ago = today - timedelta(days=3)

    return three_days_ago <= listing_date <= today
