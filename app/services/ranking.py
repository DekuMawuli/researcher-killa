from datetime import date

FLAGSHIP_VENUES = [
    "aamas", "aaai", "ijcai", "neurips", "icml", "iclr", "acl", "emnlp", "naacl",
    "colm", "hri", "chi", "umap", "webconf", "kdd", "ieee", "acm"
]

TOPIC_KEYWORDS = {
    "agents": 2.0,
    "agentic": 2.0,
    "multi-agent": 2.0,
    "human-agent": 2.0,
    "human-ai": 1.8,
    "llm agent": 2.0,
    "autonomous": 1.5,
    "tool": 1.2,
    "orchestration": 1.2,
    "interactive ai": 1.3,
}


def score_event(event: dict) -> tuple[float, float, dict]:
    text = f"{event.get('title', '')} {event.get('summary', '')} {event.get('description', '')}".lower()
    source_name = (event.get("source_name") or "").lower()
    official_url = (event.get("official_url") or "").lower()

    topical = sum(weight for kw, weight in TOPIC_KEYWORDS.items() if kw in text)
    venue = 0.0
    if any(v in text or v in source_name or v in official_url for v in FLAGSHIP_VENUES):
        venue += 2.5

    workshop_bonus = 1.5 if event.get("event_type") == "workshop" and venue > 0 else 0.0

    deadline_bonus = 0.0
    deadline = event.get("submission_deadline")
    if deadline:
        days = (deadline - date.today()).days
        if 0 <= days <= 14:
            deadline_bonus = 2.0
        elif 15 <= days <= 45:
            deadline_bonus = 1.0
        elif days < 0:
            deadline_bonus = -2.0

    generic_penalty = -1.5 if "ai conference" in text and topical < 2 else 0.0
    expired_penalty = -3.0 if event.get("status") in {"event passed", "deadline passed", "archived"} else 0.0
    source_cred = float(event.get("source_trust_score") or 0.4)

    total = topical + venue + workshop_bonus + deadline_bonus + source_cred + generic_penalty + expired_penalty

    breakdown = {
        "topical_relevance": topical,
        "venue_quality": venue,
        "workshop_under_flagship_bonus": workshop_bonus,
        "deadline_proximity_bonus": deadline_bonus,
        "source_credibility": source_cred,
        "generic_event_penalty": generic_penalty,
        "expired_event_penalty": expired_penalty,
        "total": total,
    }
    return total, venue, breakdown
