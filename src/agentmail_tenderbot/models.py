from dataclasses import dataclass, field
from typing import Any


@dataclass
class NormalizedMessage:
    message_id: str
    inbox_id: str
    from_addr: str
    subject: str
    date_sent: str
    body_text: str
    raw_payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class ClassificationResult:
    decision: str
    reasons: list[str]
    confidence: float
