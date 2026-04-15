# AgentMail Tenderbot

AgentMail Tenderbot is a Tenderbot-style email triage app rebuilt around AgentMail instead of local `.eml` files.

## What it does

- pulls inbound messages from an AgentMail inbox
- normalizes message fields for classification
- classifies relevance with an LLM
- stores results in SQLite
- supports polling now, with webhook-ready structure for later

## Architecture

Tenderbot pattern retained:
- ingest message
- normalize text
- classify relevance
- persist decision + reasons + confidence
- review/export later

Replaced for AgentMail:
- `.eml` folder parsing -> AgentMail inbox/API ingestion
- desktop GUI -> lightweight CLI/service starter
- Windows app config -> `.env` + local config

## Files

- `src/agentmail_tenderbot/config.py` - env/config loading
- `src/agentmail_tenderbot/models.py` - dataclasses for normalized messages/results
- `src/agentmail_tenderbot/storage.py` - SQLite persistence
- `src/agentmail_tenderbot/classifier.py` - LLM classification
- `src/agentmail_tenderbot/agentmail_client.py` - AgentMail intake adapter
- `src/agentmail_tenderbot/pipeline.py` - orchestration logic
- `src/agentmail_tenderbot/cli.py` - command-line entrypoint

## Setup

```bash
cd agentmail-tenderbot
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
```

Fill in `.env`:

```env
AGENTMAIL_API_KEY=your-key
AGENTMAIL_INBOX_ID=your-inbox@agentmail.to
OPENAI_API_KEY=your-openai-key
OPENAI_MODEL=gpt-4o-mini
SQLITE_PATH=./data/agentmail_tenderbot.db
MIN_CONFIDENCE=0.50
```

## Run

```bash
agentmail-tenderbot poll
```

## Next upgrades

- add webhook receiver
- add sender allowlist / trust policy
- add attachment extraction
- add review UI
- add export and auto-draft reply workflows

## Security note

Inbound email is untrusted input. Do not let raw email content directly control actions. Add sender allowlisting and/or a review queue before any automated reply or external action.
