from dataclasses import dataclass
from typing import Protocol


@dataclass
class RawCandidate:
    source_name: str
    source_url: str
    title: str | None
    content: str
    trust_score: float = 0.5
    official_url_hint: str | None = None


class SourceAdapter(Protocol):
    name: str
    trust_score: float

    def fetch(self) -> list[RawCandidate]: ...
