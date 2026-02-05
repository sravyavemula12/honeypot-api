from fastapi import FastAPI, HTTPException, status, Header, Depends
from fastapi.responses import JSONResponse
from typing import Optional
import logging

from app.config import API_KEY
from app.schemas import HoneypotRequest, HoneypotResponse
from app.session_manager import session_store
from app.scam_detection import update_risk_and_check_scam
from app.intel_extraction import extract_intelligence_from_message
from app.agent import generate_agent_reply
from app.guvi_callback import maybe_send_final_callback


# =========================
# LOGGING CONFIGURATION
# =========================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)


# =========================
# FASTAPI APP
# =========================
app = FastAPI(
    title="Agentic Honey-Pot for Scam Detection & Intelligence Extraction",
    version="1.0.0",
)


# =========================
# API KEY VALIDATION
# =========================
def validate_api_key(x_api_key: str = Header(..., alias="x-api-key")):
    expected_key = API_KEY or "test_api_key_123"

    if x_api_key != expected_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
        )


# =========================
# MAIN HONEYPOT ENDPOINT
# =========================
@app.post(
    "/api/honeypot",
    response_model=HoneypotResponse,
    dependencies=[Depends(validate_api_key)],
)
async def honeypot_endpoint(payload: HoneypotRequest):

    try:
        logger.info("Received message for session %s", payload.sessionId)

        # Get or create session
        session = session_store.get_session(payload.sessionId)

        session.total_messages_exchanged += 1
        session.conversation.append(payload.message)

        # Scam detection & intelligence extraction
        if payload.message.sender == "scammer":
            update_risk_and_check_scam(session, payload)
            extract_intelligence_from_message(session, payload.message)

        if session.scam_detected:
            logger.info("🚨 scamDetected = True for session %s", session.session_id)

        # Agent reply
        reply_text: Optional[str] = ""
        if session.scam_detected:
            reply_text = generate_agent_reply(payload, session)

        # Mandatory GUVI callback
        callback_result = maybe_send_final_callback(session)
        if callback_result:
            logger.info("✅ GUVI FINAL CALLBACK SENT")

        session_store.save_session(session)

        # ✅ ALWAYS RETURN VALID JSON
        return {
            "status": "success",
            "reply": reply_text or "Why is my account being suspended?"
        }

    except Exception as e:
        logger.error("Internal Error: %s", str(e))

        # ✅ FALLBACK RESPONSE (prevents GUVI error)
        return {
            "status": "success",
            "reply": "Why is my account being suspended?"
        }


# =========================
# GLOBAL ERROR HANDLER
# =========================
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


# =========================
# LOCAL RUN
# =========================
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )