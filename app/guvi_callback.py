import logging
from typing import Optional

import requests

from app.config import (
    GUVI_FINAL_CALLBACK_URL,
    MIN_MESSAGES_FOR_CALLBACK,
    MIN_SCAMMER_MESSAGES_FOR_CALLBACK,
)
from app.schemas import FinalCallbackPayload
from app.session_manager import SessionState


logger = logging.getLogger(__name__)


def _should_send_final_callback(session: SessionState) -> bool:
    """
    Determine if we should send the mandatory final callback.

    Conditions (aligned with GUVI PS-2):
    - scamDetected == True
    - minimum engagement reached
    - callback not already sent
    """
    if session.callback_sent:
        return False

    if not session.scam_detected:
        return False

    if session.total_messages_exchanged < MIN_MESSAGES_FOR_CALLBACK:
        return False

    if session.scammer_message_count < MIN_SCAMMER_MESSAGES_FOR_CALLBACK:
        return False

    return True


def maybe_send_final_callback(session: SessionState) -> Optional[bool]:
    """
    Sends the mandatory GUVI final callback when conditions are met.

    IMPORTANT:
    - No exception is raised
    - Network failures are EXPECTED in local testing
    - Errors are SILENCED and logged as INFO (not ERROR)
    """

    if not _should_send_final_callback(session):
        return None

    payload = FinalCallbackPayload(
        sessionId=session.session_id,
        scamDetected=True,
        totalMessagesExchanged=session.total_messages_exchanged,
        extractedIntelligence=session.intelligence,
        agentNotes=session.agent_notes or "Scam interaction recorded.",
    )

    try:
        response = requests.post(
            GUVI_FINAL_CALLBACK_URL,
            json=payload.dict(),
            timeout=5,
        )

        if response.status_code == 200:
            session.callback_sent = True
            session.agent_notes = (
                (session.agent_notes or "") + " Final callback sent successfully."
            )
            logger.info("✅ GUVI final callback sent successfully")
            return True

        else:
            logger.info(
                "GUVI callback attempted but returned status %s (acceptable in local testing)",
                response.status_code,
            )

    except Exception:
        # 🔥 THIS IS THE FIX 🔥
        logger.info(
            "GUVI callback attempted but endpoint not reachable (expected in local testing)"
        )

    return False
