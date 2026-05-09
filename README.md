# Parcel Wing Python Example App

A tiny FastAPI web app that demonstrates sending a test email with the official `parcelwing` Python SDK.

It is intentionally small enough to use as both:

1. A real-world smoke test for the Parcel Wing Python SDK.
2. A starter example for developers who want to send their first email from a Python web app.

## What it includes

- FastAPI server
- Official `parcelwing` Python SDK
- Lightweight HTML/CSS/JavaScript UI
- A local browser form for entering an API key, sender, recipient, subject, and message body
- Optional `PARCELWING_API_KEY` and `PARCELWING_BASE_URL` environment variables for repeat testing

## Requirements

- Python 3.9 or newer
- A Parcel Wing API key. Don't have one? Sign up at <https://parcelwing.com/signup>
- A verified sending domain in Parcel Wing

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e .
cp .env.example .env
python -m uvicorn app.main:app --reload --port 3000
```

Then open:

```text
http://localhost:3000
```

Paste your Parcel Wing API key, fill in the sender and recipient fields, and send a test email.

## Environment variables

You can create a `.env` file or export these in your shell:

```bash
PARCELWING_API_KEY=pw_live_your_api_key_here
PARCELWING_BASE_URL=https://parcelwing.com
PORT=3000
```

The app still lets you override the API key and base URL from the UI. API keys are only used by the local server for the current request and are not stored by the app.

## Using the SDK directly

```python
from parcelwing import ParcelWing

client = ParcelWing(api_key="pw_live_your_api_key_here")

emails = client.emails.send(
    from_="Acme <hello@yourdomain.com>",
    to="person@example.com",
    subject="Hello from Parcel Wing",
    text="It works.",
)

print(emails[0]["id"])
```

## If the Python SDK is not on PyPI yet

During early development, install the SDK from a local checkout next to this repo:

```bash
git clone https://github.com/parcelwing/parcelwing-python ../parcelwing-python
pip install -e ../parcelwing-python
pip install -e .
```

Or temporarily install it directly from GitHub after the SDK repo is pushed:

```bash
pip install "parcelwing @ git+https://github.com/parcelwing/parcelwing-python.git"
```

## Project structure

```text
.
├── app
│   ├── main.py
│   └── static
│       ├── app.js
│       ├── index.html
│       └── styles.css
├── tests
│   └── test_app.py
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## Notes

- The browser calls the local FastAPI server.
- The FastAPI server creates a `ParcelWing` client and calls `client.emails.send(...)`.
- This keeps your Parcel Wing API key on the server side instead of shipping it to browser JavaScript in production apps.
- This app is meant for local testing and as a starter pattern, not as a complete production email service.
