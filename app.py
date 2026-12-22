
from datetime import date, timedelta, datetime
from zoneinfo import ZoneInfo

def is_recent_listing(item):
    """Tarihi doğrulanabilen son 3 günlük ilanları kabul eder."""

    page_age = item.get("page_age")

    if not page_age:
        return False

    try:
        if isinstance(page_age, datetime):
            listing_date = page_age.astimezone(
                ZoneInfo("Europe/Istanbul")
            ).date() if page_age.tzinfo else page_age.date()

        elif isinstance(page_age, date):
            listing_date = page_age

        elif isinstance(page_age, str):
            try:
                listing_datetime = datetime.fromisoformat(
                    page_age.replace("Z", "+00:00")
                )

                if listing_datetime.tzinfo:
                    listing_datetime = listing_datetime.astimezone(
                        ZoneInfo("Europe/Istanbul")
                    )

                listing_date = listing_datetime.date()

            except ValueError:
                listing_date = date.fromisoformat(page_age[:10])

        else:
            return False

    except (ValueError, TypeError, AttributeError):
        return False

    today = datetime.now(
        ZoneInfo("Europe/Istanbul")
    ).date()

    three_days_ago = today - timedelta(days=3)

    return three_days_ago <= listing_date <= today
