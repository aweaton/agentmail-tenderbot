import json

from openai import OpenAI

from .models import ClassificationResult, NormalizedMessage


def build_prompt(message: NormalizedMessage) -> str:
    return (
        "Classify this email for actionability and fit.\n\n"
        "Return JSON with this exact schema:\n"
        "{\n"
        '  "decision": "yes" | "no",\n'
        '  "reasons": ["reason 1", "reason 2"],\n'
        '  "confidence": 0.0\n'
        "}\n\n"
        f"From: {message.from_addr}\n"
        f"Subject: {message.subject}\n"
        f"Date: {message.date_sent}\n\n"
        f"Body:\n{message.body_text}\n"
    )


class Classifier:
    def __init__(self, api_key: str, model: str, system_profile: str, min_confidence: float):
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.system_profile = system_profile
        self.min_confidence = min_confidence

    def classify(self, message: NormalizedMessage) -> ClassificationResult:
        response = self.client.chat.completions.create(
            model=self.model,
            temperature=0.2,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": self.system_profile},
                {"role": "user", "content": build_prompt(message)},
            ],
        )
        content = response.choices[0].message.content or "{}"
        data = json.loads(content)

        decision = data.get("decision", "no")
        reasons = data.get("reasons", [])
        confidence = float(data.get("confidence", 0.0))

        if confidence < self.min_confidence:
            decision = "no"
            reasons = [f"Overridden to no: confidence {confidence:.2f} < {self.min_confidence:.2f}"] + reasons

        return ClassificationResult(decision=decision, reasons=reasons, confidence=confidence)
