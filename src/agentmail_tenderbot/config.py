import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class Settings:
    agentmail_api_key: str
    agentmail_inbox_id: str
    openai_api_key: str
    openai_model: str
    sqlite_path: str
    min_confidence: float
    system_profile: str


def load_settings() -> Settings:
    load_dotenv()

    settings = Settings(
        agentmail_api_key=os.getenv("AGENTMAIL_API_KEY", ""),
        agentmail_inbox_id=os.getenv("AGENTMAIL_INBOX_ID", ""),
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        sqlite_path=os.getenv("SQLITE_PATH", "./data/agentmail_tenderbot.db"),
        min_confidence=float(os.getenv("MIN_CONFIDENCE", "0.50")),
        system_profile=os.getenv(
            "SYSTEM_PROFILE",
            "You are an email triage assistant for a business. Decide whether the email needs action and explain why.",
        ),
    )

    missing = [
        name
        for name, value in [
            ("AGENTMAIL_API_KEY", settings.agentmail_api_key),
            ("AGENTMAIL_INBOX_ID", settings.agentmail_inbox_id),
            ("OPENAI_API_KEY", settings.openai_api_key),
        ]
        if not value
    ]
    if missing:
        raise RuntimeError(f"Missing required env vars: {', '.join(missing)}")

    return settings
