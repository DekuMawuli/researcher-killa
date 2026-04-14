from datetime import date


def compute_status(event: dict) -> str:
    today = date.today()
    deadline = event.get("submission_deadline")
    end_date = event.get("event_end_date")

    if deadline and deadline < today:
        if end_date and end_date >= today:
            return "deadline passed"
    if deadline and 0 <= (deadline - today).days <= 7:
        return "deadline soon"
    if end_date and end_date < today:
        return "event passed"
    if deadline and deadline >= today:
        return "open"
    return "upcoming"
