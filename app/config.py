import os

"""
Central configuration for the honeypot service.

For hackathon + local testing:
- API key is fixed to match Swagger testing
- Can be moved to environment variable later if needed
"""

# ✅ FIXED API KEY (must match Swagger header)
DEFAULT_API_KEY = "test_api_key_123"

# Public API key used to validate incoming requests
API_KEY = os.getenv("HONEYPOT_API_KEY", DEFAULT_API_KEY)


# GUVI final callback URL (as specified in the problem statement)
GUVI_FINAL_CALLBACK_URL = (
    "https://hackathon.guvi.in/api/updateHoneyPotFinalResult"
)


# Scam detection configuration
SCAM_RISK_THRESHOLD = 5  # When crossed, scamDetected becomes True


# Engagement configuration for final callback
MIN_MESSAGES_FOR_CALLBACK = 6
MIN_SCAMMER_MESSAGES_FOR_CALLBACK = 3
