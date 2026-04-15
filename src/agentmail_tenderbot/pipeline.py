from .agentmail_client import AgentMailSource
from .classifier import Classifier
from .storage import Storage


class Pipeline:
    def __init__(self, source: AgentMailSource, classifier: Classifier, storage: Storage):
        self.source = source
        self.classifier = classifier
        self.storage = storage

    def poll_once(self, limit: int = 25) -> list[dict]:
        out: list[dict] = []
        for msg in self.source.list_messages(limit=limit):
            self.storage.upsert_message(msg)
            if self.storage.is_classified(msg.message_id):
                continue

            result = self.classifier.classify(msg)
            self.storage.save_result(msg.message_id, result)
            out.append(
                {
                    "message_id": msg.message_id,
                    "from": msg.from_addr,
                    "subject": msg.subject,
                    "decision": result.decision,
                    "confidence": result.confidence,
                    "reasons": result.reasons,
                }
            )
        return out
