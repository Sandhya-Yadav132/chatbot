
import secrets
import hashlib
import hmac
from datetime import datetime, timedelta, timezone


OTP_EXPIRY_MINUTES = 2


def generate_otp() -> str:
    """
    Generate a secure 6-digit OTP.
    """
    return f"{secrets.randbelow(1000000):06d}"


def hash_otp(otp: str) -> str:
    """
    Convert OTP into a SHA-256 hash.
    """
    return hashlib.sha256(otp.encode()).hexdigest()


def verify_otp(entered_otp: str, stored_hash: str) -> bool:
    """
    Verify entered OTP against the stored hash.
    """
    entered_hash = hash_otp(entered_otp)

    return hmac.compare_digest(entered_hash, stored_hash)


def get_otp_expiry() -> datetime:
    """
    Calculate OTP expiry time (2 minutes).
    """
    return datetime.now(timezone.utc) + timedelta(
        minutes=OTP_EXPIRY_MINUTES
    )
