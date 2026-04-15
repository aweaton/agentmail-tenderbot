from agentmail import AgentMail

from .models import NormalizedMessage


class AgentMailSource:
    def __init__(self, api_key: str, inbox_id: str):
        self.client = AgentMail(api_key=api_key)
        self.inbox_id = inbox_id

    def list_messages(self, limit: int = 25) -> list[NormalizedMessage]:
        messages = self.client.inboxes.messages.list(inbox_id=self.inbox_id, limit=limit)
        normalized: list[NormalizedMessage] = []

        for item in getattr(messages, "messages", []):
            sender = ""
            from_value = getattr(item, "from_", None) or getattr(item, "from", None) or []
            if from_value:
                first = from_value[0]
                sender = getattr(first, "email", "") or first.get("email", "")

            body_text = (
                getattr(item, "text", None)
                or getattr(item, "text_content", None)
                or getattr(item, "html", None)
                or ""
            )

            message_id = getattr(item, "message_id", None) or getattr(item, "id", None)
            if not message_id:
                continue

            normalized.append(
                NormalizedMessage(
                    message_id=str(message_id),
                    inbox_id=self.inbox_id,
                    from_addr=sender,
                    subject=getattr(item, "subject", "") or "",
                    date_sent=str(getattr(item, "created_at", "") or getattr(item, "date", "")),
                    body_text=body_text,
                    raw_payload=item.model_dump() if hasattr(item, "model_dump") else {},
                )
            )

        return normalized
