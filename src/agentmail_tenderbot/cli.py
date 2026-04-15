import argparse
import json

from .agentmail_client import AgentMailSource
from .classifier import Classifier
from .config import load_settings
from .pipeline import Pipeline
from .storage import Storage


def main() -> None:
    parser = argparse.ArgumentParser(description="AgentMail Tenderbot")
    subparsers = parser.add_subparsers(dest="command", required=True)

    poll = subparsers.add_parser("poll", help="Poll AgentMail inbox and classify new messages")
    poll.add_argument("--limit", type=int, default=25)

    args = parser.parse_args()
    settings = load_settings()

    storage = Storage(settings.sqlite_path)
    try:
        source = AgentMailSource(settings.agentmail_api_key, settings.agentmail_inbox_id)
        classifier = Classifier(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            system_profile=settings.system_profile,
            min_confidence=settings.min_confidence,
        )
        pipeline = Pipeline(source, classifier, storage)

        if args.command == "poll":
            results = pipeline.poll_once(limit=args.limit)
            print(json.dumps(results, indent=2))
    finally:
        storage.close()


if __name__ == "__main__":
    main()
