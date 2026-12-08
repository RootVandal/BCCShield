from datetime import datetime

from sqlalchemy import JSON, BigInteger, Boolean, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


def now() -> datetime:
    return datetime.now()


class Client(Base):
    __tablename__ = "clients"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    age: Mapped[int] = mapped_column(Integer)
    phone: Mapped[str] = mapped_column(String(32))
    balance: Mapped[float] = mapped_column(Float, default=0)
    shield_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    protection_mode: Mapped[str] = mapped_column(String(8), default="off")  # off / on
    language: Mapped[str] = mapped_column(String(4), default="ru")
    deposit: Mapped[float] = mapped_column(Float, default=0)                  # savings deposit (can be closed early)
    # "Telecom Antifraud" pilot: the mobile operator reports a suspicious call to the bank before any transfer
    telecom_alert_until: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    # a remote-access app (AnyDesk, RustDesk…) is running on the phone: the bank app sees it, no audio involved
    remote_app: Mapped[str | None] = mapped_column(String(24), nullable=True)
    # BCC Fraud DNA: the device the client is operating from right now and, for the demo, a forced session hour.
    # In production these come from the bank app (device fingerprint) and the real clock; here the presenter can
    # simulate a login from a new device at an unusual hour (see POST /api/clients/{id}/session).
    device_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    session_hour: Mapped[int | None] = mapped_column(Integer, nullable=True)


class TrustedContact(Base):
    """A person who confirms the client's risky operations. A client can have several.

    status: approval (an existing trusted contact must allow adding them) -> invited (waits for the person to
    accept in Telegram) -> active. declined / removed are kept for the history.
    """
    __tablename__ = "trusted_contacts"
    id: Mapped[int] = mapped_column(primary_key=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"))
    name: Mapped[str] = mapped_column(String(120))
    relation: Mapped[str] = mapped_column(String(40))
    phone: Mapped[str] = mapped_column(String(32), default="")
    telegram_chat_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    link_code: Mapped[str] = mapped_column(String(24), default="")
    amount_threshold: Mapped[float] = mapped_column(Float, default=100_000)   # confirm transfers from this amount
    status: Mapped[str] = mapped_column(String(16), default="active")
    confirm_new: Mapped[bool] = mapped_column(Boolean, default=True)          # confirm transfers to new people
    confirm_loans: Mapped[bool] = mapped_column(Boolean, default=True)        # confirm loans
    notify_all: Mapped[bool] = mapped_column(Boolean, default=True)           # see every transfer
    verify_phone: Mapped[bool] = mapped_column(Boolean, default=True)         # Telegram number must match `phone`
    created_at: Mapped[datetime | None] = mapped_column(DateTime, default=now, nullable=True)


class Account(Base):
    __tablename__ = "accounts"
    id: Mapped[int] = mapped_column(primary_key=True)
    client_id: Mapped[int | None] = mapped_column(ForeignKey("clients.id"), nullable=True)
    owner_name: Mapped[str] = mapped_column(String(120))
    bank: Mapped[str] = mapped_column(String(32))
    card_mask: Mapped[str] = mapped_column(String(32))
    card_key: Mapped[str] = mapped_column(String(48), index=True)  # bank:last4 or phone:+7...
    kind: Mapped[str] = mapped_column(String(16), default="person")  # person/merchant/employer/cash
    is_external: Mapped[bool] = mapped_column(Boolean, default=False)
    opened_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    risk_score: Mapped[float] = mapped_column(Float, default=0)
    features: Mapped[dict] = mapped_column(JSON, default=dict)
    flags: Mapped[dict] = mapped_column(JSON, default=dict)


class Transfer(Base):
    __tablename__ = "transfers"
    id: Mapped[int] = mapped_column(primary_key=True)
    from_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), index=True)
    to_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), index=True)
    amount: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)
    status: Mapped[str] = mapped_column(String(20), default="completed")
    risk_score: Mapped[float] = mapped_column(Float, default=0)
    risk_level: Mapped[str] = mapped_column(String(8), default="low")
    reasons: Mapped[list] = mapped_column(JSON, default=list)
    context: Mapped[dict] = mapped_column(JSON, default=dict)
    cooling_until: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    decided_by: Mapped[str | None] = mapped_column(String(32), nullable=True)
    false_positive: Mapped[bool] = mapped_column(Boolean, default=False)
    synthetic: Mapped[bool] = mapped_column(Boolean, default=False)
    # transfer / cash (withdrawal at a cash desk or ATM) / deposit (early deposit closure to the card)
    kind: Mapped[str] = mapped_column(String(16), default="transfer")


class Loan(Base):
    __tablename__ = "loans"
    id: Mapped[int] = mapped_column(primary_key=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"))
    amount: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    status: Mapped[str] = mapped_column(String(16), default="approved")  # pending_relative / cooling / approved / rejected
    decided_by: Mapped[str | None] = mapped_column(String(32), nullable=True)
    cooling_until: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    reasons: Mapped[list] = mapped_column(JSON, default=list)


class CallSession(Base):
    __tablename__ = "call_sessions"
    id: Mapped[int] = mapped_column(primary_key=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"))
    started_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    risk_score: Mapped[float] = mapped_column(Float, default=0)
    risk_history: Mapped[list] = mapped_column(JSON, default=list)
    matched_phrases: Mapped[list] = mapped_column(JSON, default=list)
    llm_verdict: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String(16), default="active")  # active/ended
    # "phone": the call itself, as iOS CallKit / Android TelephonyCallback report it (no audio, no number on iOS);
    # "speaker": the optional check of a speakerphone conversation. A phone call can get a speaker check on top.
    source: Mapped[str] = mapped_column(String(12), default="speaker")
    caller: Mapped[str] = mapped_column(String(40), default="")
    caller_kind: Mapped[str] = mapped_column(String(12), default="")   # contact / unknown / hidden
    incoming: Mapped[bool] = mapped_column(Boolean, default=True)
    context_risk: Mapped[float] = mapped_column(Float, default=0)       # from the call's context
    speech_risk: Mapped[float] = mapped_column(Float, default=0)        # from the speakerphone check, if any


class BehaviorProfile(Base):
    """BCC Fraud DNA: one row per client — the normal "financial handwriting" learnt from their own history.

    Every completed, non-rejected, non-decoy operation updates it (app/dna/profile.py). Rejected-by-family,
    decoy and fraud operations never enter the profile, so the scammer cannot teach the bank his own pattern.
    """
    __tablename__ = "behavior_profiles"
    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"), primary_key=True)
    amount: Mapped[dict] = mapped_column(JSON, default=dict)        # {median, p95, min, max, mean}
    hours: Mapped[list] = mapped_column(JSON, default=list)         # 24 counts: how often the client acts each hour
    devices: Mapped[list] = mapped_column(JSON, default=list)       # [{device_id, name, first_seen}]
    recipients: Mapped[list] = mapped_column(JSON, default=list)    # [{account_id, count}] — frequent recipients
    fill: Mapped[dict] = mapped_column(JSON, default=dict)          # {median, samples} — form fill time, seconds
    paths: Mapped[list] = mapped_column(JSON, default=list)         # [{path, count}] — frequent screen sequences
    ops_count: Mapped[int] = mapped_column(Integer, default=0)      # operations the profile was built from
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class AntifraudSignal(Base):
    __tablename__ = "antifraud_signals"
    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"))
    direction: Mapped[str] = mapped_column(String(4))  # out / in
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
