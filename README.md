## Agentic Honey-Pot for Scam Detection & Intelligence Extraction

Backend-only FastAPI implementation for the GUVI hackathon Problem Statement 2.

### Tech Stack

- **Python**: 3.10+
- **Framework**: FastAPI
- **Models**: Pydantic
- **Server**: uvicorn
- **HTTP client**: requests

### Project Structure

- `main.py` — FastAPI app and `/api/honeypot` endpoint
- `app/config.py` — configuration and constants (API key, thresholds, callback URL)
- `app/schemas.py` — Pydantic models for request/response and callback payload
- `app/session_manager.py` — in-memory session store and state
- `app/scam_detection.py` — rule-based, explainable scam risk scoring
- `app/intel_extraction.py` — intelligence extraction utilities
- `app/agent.py` — agentic honeypot reply logic
- `app/guvi_callback.py` — mandatory GUVI final callback implementation

### Install & Run

```bash
cd e:\Pro-Garuda
pip install -r requirements.txt

# Optionally override API key (default is YOUR_SECRET_API_KEY)
$env:HONEYPOT_API_KEY="YOUR_SECRET_API_KEY"

uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### API Usage

- Endpoint: `POST /api/honeypot`
- Header: `x-api-key: YOUR_SECRET_API_KEY` (or the value set in `HONEYPOT_API_KEY`)
- Body (must match spec exactly):

```json
{
  "sessionId": "string",
  "message": {
    "sender": "scammer",
    "text": "Your account will be blocked today, send OTP now",
    "timestamp": 1738560000
  },
  "conversationHistory": [],
  "metadata": {
    "channel": "SMS",
    "language": "English",
    "locale": "IN"
  }
}
```

Response:

```json
{
  "status": "success",
  "reply": "string"
}
```

