from slugify import slugify


def normalize_event(parsed: dict) -> dict:
    title = (parsed.get("title") or "unknown").strip()
    parsed["title"] = title
    parsed["slug"] = slugify(title)
    parsed["event_type"] = (parsed.get("event_type") or "unknown").lower()
    parsed["location"] = parsed.get("location") or "unknown"
    parsed["mode"] = parsed.get("mode") or "unknown"
    parsed["topics"] = parsed.get("topics") or []
    parsed["tags"] = parsed.get("tags") or []
    return parsed
