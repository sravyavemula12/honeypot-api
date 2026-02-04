import re
from typing import List

from app.session_manager import SessionState
from app.schemas import Message


BANK_ACCOUNT_REGEX = re.compile(r"\b\d{9,18}\b")
UPI_ID_REGEX = re.compile(r"\b[a-zA-Z0-9.\-_]{3,}@[a-zA-Z]{3,}\b")
PHONE_REGEX = re.compile(r"\b(?:\+?\d{1,3})?[6-9]\d{9}\b")
URL_REGEX = re.compile(
    r"\bhttps?://[a-zA-Z0-9\-._~:/?#\[\]@!$&'()*+,;=%]+\b",
    re.IGNORECASE,
)

SUSPICIOUS_KEYWORDS: List[str] = [
    "kyc",
    "verification",
    "lottery",
    "prize",
    "jackpot",
    "refund",
    "cashback",
    "blocked",
    "suspend",
    "urgent",
    "otp",
    "upi",
    "payment",
    "transaction",
]


def _extend_unique(target: List[str], items: List[str]) -> None:
    """
    Extend a list with unique items only.
    """
    for item in items:
        if item not in target:
            target.append(item)


def extract_intelligence_from_message(
    session: SessionState,
    message: Message,
) -> None:
    """
    Extract scam-related intelligence from a single scammer message.

    This function ONLY acts on scammer messages, and stores intelligence
    cumulatively at the session level.
    """
    text = message.text

    bank_accounts = BANK_ACCOUNT_REGEX.findall(text)
    upi_ids = UPI_ID_REGEX.findall(text)
    phone_numbers = PHONE_REGEX.findall(text)
    links = URL_REGEX.findall(text)

    # Simple keyword capture (store raw keywords found)
    text_lower = text.lower()
    found_keywords = [kw for kw in SUSPICIOUS_KEYWORDS if kw in text_lower]

    _extend_unique(session.intelligence.bankAccounts, bank_accounts)
    _extend_unique(session.intelligence.upiIds, upi_ids)
    _extend_unique(session.intelligence.phoneNumbers, phone_numbers)
    _extend_unique(session.intelligence.phishingLinks, links)
    _extend_unique(session.intelligence.suspiciousKeywords, found_keywords)

