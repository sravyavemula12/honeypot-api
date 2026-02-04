import re
from typing import List

from app.config import SCAM_RISK_THRESHOLD
from app.session_manager import SessionState
from app.schemas import HoneypotRequest


# Simple keyword-based indicators.
URGENCY_KEYWORDS: List[str] = [
    "immediately",
    "urgent",
    "asap",
    "right now",
    "today itself",
    "blocked today",
    "last warning",
    "final notice",
]

BANK_IMPERSONATION_KEYWORDS: List[str] = [
    "bank",
    "account blocked",
    "kYC",
    "kyc verification",
    "update your kyc",
    "reserve bank",
    "rbi",
    "credit card",
    "debit card",
]

OTP_OR_UPI_KEYWORDS: List[str] = [
    "otp",
    "one time password",
    "upI",
    "upi pin",
    "transaction pin",
    "send money",
    "pay now",
    "payment link",
]

THREAT_KEYWORDS: List[str] = [
    "legal action",
    "police",
    "fir",
    "case will be filed",
    "penalty",
    "fine",
    "suspend",
    "blocked",
]

REPEATED_PAYMENT_KEYWORDS: List[str] = [
    "pay",
    "payment",
    "amount",
    "transfer",
    "send",
]


def _count_occurrences(text: str, keywords: List[str]) -> int:
    """
    Count how many of the given keywords appear in the text.
    """
    text_lower = text.lower()
    return sum(1 for kw in keywords if kw.lower() in text_lower)


def _compute_message_risk(text: str) -> int:
    """
    Compute a simple heuristic risk score for a single message.
    """
    score = 0

    score += 2 * _count_occurrences(text, URGENCY_KEYWORDS)
    score += 2 * _count_occurrences(text, BANK_IMPERSONATION_KEYWORDS)
    score += 3 * _count_occurrences(text, OTP_OR_UPI_KEYWORDS)
    score += 2 * _count_occurrences(text, THREAT_KEYWORDS)

    # Repeated payment mentions increase risk further.
    payment_hits = _count_occurrences(text, REPEATED_PAYMENT_KEYWORDS)
    if payment_hits >= 2:
        score += 2
    elif payment_hits == 1:
        score += 1

    return score


def update_risk_and_check_scam(
    session: SessionState,
    payload: HoneypotRequest,
) -> None:
    """
    Update cumulative risk for this session and flag scam when threshold crossed.

    IMPORTANT: We do NOT classify messages independently.
    Risk is accumulated per-session and scam intent is confirmed only when
    the cumulative score crosses SCAM_RISK_THRESHOLD.
    """
    message_text = payload.message.text

    # Increase scammer message count
    session.scammer_message_count += 1

    # Compute risk for this new message and add to cumulative score
    incremental_risk = _compute_message_risk(message_text)
    session.risk_score += incremental_risk

    # Mark scam detected only when cumulative risk is high enough
    if not session.scam_detected and session.risk_score >= SCAM_RISK_THRESHOLD:
        session.scam_detected = True
        # First time we detect the scam, note this for GUVI callback notes
        session.agent_notes = (
            session.agent_notes
            + f"Scam intent confirmed after risk score {session.risk_score}. "
        )

