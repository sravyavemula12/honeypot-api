from typing import List

from app.session_manager import SessionState
from app.schemas import HoneypotRequest, Message


PERSONA_DESCRIPTION = (
    "You are a cautious but slightly naive person who is being targeted "
    "by a potential scammer. Your goal is to keep the scammer engaged, "
    "ask for clarifications, and politely delay any payment or OTP "
    "sharing without ever revealing that you suspect a scam."
)


def _build_conversation_context(
    payload: HoneypotRequest,
    session: SessionState,
) -> List[Message]:
    """
    Combine client-side history with server-side conversation for context.
    """
    # Prefer server-side conversation as ground truth, but also include
    # conversationHistory from the client to stay aligned with the spec.
    if session.conversation:
        return session.conversation
    return payload.conversationHistory + [payload.message]


def generate_agent_reply(
    payload: HoneypotRequest,
    session: SessionState,
) -> str:
    """
    Generate a believable, human-like reply once scam is confirmed.

    This is intentionally rule-based (no external AI calls) but tries to:
    - Maintain a consistent persona
    - Adapt based on latest scammer message
    - Avoid sharing OTP, PIN, or money
    """
    conversation = _build_conversation_context(payload, session)
    last_msg = conversation[-1]
    last_text_lower = last_msg.text.lower()

    # Basic adaptive replies based on what the scammer is asking for.
    if "otp" in last_text_lower or "one time password" in last_text_lower:
        reply = (
            "I didn't receive any OTP yet. Can you explain why this OTP "
            "is needed and who will be able to see it? I'm a bit confused."
        )
    elif "upi" in last_text_lower or "payment" in last_text_lower:
        reply = (
            "The payment part is not clear to me. Can you share the full "
            "details again, including the exact reason and any official "
            "reference number? I need to be sure before I do anything."
        )
    elif "bank" in last_text_lower or "account" in last_text_lower:
        reply = (
            "This sounds serious. Which branch or official number can I "
            "call to verify this issue directly? Please share all details."
        )
    elif "link" in last_text_lower or "click" in last_text_lower:
        reply = (
            "The link is not opening properly on my side. Can you tell me "
            "exactly what will happen after I open it?"
        )
    else:
        # Generic, slightly hesitant reply
        reply = (
            "I'm trying to understand this properly. Can you explain the "
            "steps one by one, and also confirm your full name and "
            "official contact number?"
        )

    # Append a subtle delay behavior to keep them engaged
    reply += " I may take a little time, please don't rush me."

    # Update agent notes minimally for callback
    session.agent_notes = (
        session.agent_notes + "Agent replied to maintain engagement. "
    )

    return reply

