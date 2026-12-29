"""Modern hashes for new passwords; upgrade a legacy SHA-256 only after verified login."""
import hashlib
import hmac
import re
from werkzeug.security import generate_password_hash, check_password_hash


def hash_password(password):
    return generate_password_hash(password, method='scrypt')


def verify_password(stored, password):
    if not isinstance(stored, str) or not isinstance(password, str) or len(password) > 1024:
        return False, False
    if re.fullmatch(r'[0-9a-f]{64}', stored):
        ok = hmac.compare_digest(stored, hashlib.sha256(password.encode()).hexdigest())
        return ok, ok
    try:
        ok = check_password_hash(stored, password)
    except (ValueError, TypeError):
        return False, False
    return ok, False
