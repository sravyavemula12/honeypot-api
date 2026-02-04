from typing import List, Literal, Optional
from pydantic import BaseModel, Field


SenderType = Literal["scammer", "user"]
ChannelType = Literal["SMS", "WhatsApp", "Email", "Chat"]
LanguageType = Literal["English", "Tamil", "Hindi", "Malayalam", "Telugu"]


class Message(BaseModel):
    """
    Represents one message in the conversation.
    """

    sender: SenderType = Field(
        ...,
        description='Who sent the message: "scammer" or "user".',
    )
    text: str = Field(..., description="Raw text content of the message.")
    timestamp: float = Field(
        ...,
        description="Unix timestamp (number) when the message was sent.",
    )


class Metadata(BaseModel):
    """
    Metadata about the channel and locale.
    """

    channel: ChannelType
    language: LanguageType
    locale: str = Field(..., description="Locale code, e.g., 'IN'.")


class HoneypotRequest(BaseModel):
    """
    Input payload for POST /api/honeypot.

    IMPORTANT: This schema mirrors the specification exactly.
    """

    sessionId: str
    message: Message
    conversationHistory: List[Message] = Field(
        default_factory=list,
        description="History of previous messages in the conversation.",
    )
    metadata: Metadata


class Intelligence(BaseModel):
    """
    Structured scam-related intelligence stored per session.
    """

    bankAccounts: List[str] = Field(default_factory=list)
    upiIds: List[str] = Field(default_factory=list)
    phishingLinks: List[str] = Field(default_factory=list)
    phoneNumbers: List[str] = Field(default_factory=list)
    suspiciousKeywords: List[str] = Field(default_factory=list)


class HoneypotResponse(BaseModel):
    """
    Response format when the agent is active.

    The spec only mandates:
        { "status": "success", "reply": "string" }
    """

    status: Literal["success"]
    reply: str


class FinalCallbackPayload(BaseModel):
    """
    Payload expected by GUVI final callback endpoint.
    This MUST match the specification exactly.
    """

    sessionId: str
    scamDetected: bool
    totalMessagesExchanged: int
    extractedIntelligence: Intelligence
    agentNotes: str

