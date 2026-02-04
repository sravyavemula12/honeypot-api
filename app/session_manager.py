from typing import Dict, List
from dataclasses import dataclass, field

from app.schemas import Message, Intelligence


@dataclass
class SessionState:
    """
    In-memory representation of one honeypot session.

    This keeps track of:
    - cumulative scam risk
    - whether scam is detected
    - whether final callback was already sent
    - total messages exchanged
    - scammer-specific message count
    - extracted intelligence
    - conversation history (server-side copy)
    - free-form agent notes
    """

    session_id: str
    risk_score: int = 0
    scam_detected: bool = False
    callback_sent: bool = False

    total_messages_exchanged: int = 0
    scammer_message_count: int = 0

    intelligence: Intelligence = field(default_factory=Intelligence)
    conversation: List[Message] = field(default_factory=list)
    agent_notes: str = ""


class SessionStore:
    """
    Simple in-memory session store.
    For hackathon purposes, this is sufficient.
    """

    def __init__(self) -> None:
        self._store: Dict[str, SessionState] = {}

    def get_session(self, session_id: str) -> SessionState:
        if session_id not in self._store:
            self._store[session_id] = SessionState(session_id=session_id)
        return self._store[session_id]

    def save_session(self, session: SessionState) -> None:
        self._store[session.session_id] = session


session_store = SessionStore()

