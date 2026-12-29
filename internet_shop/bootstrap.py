"""Explicit first-admin creation; never reset or elevate an existing user."""
from sqlalchemy.exc import IntegrityError
from runtime_security import required_admin_identity
from internet_shop.passwords import hash_password


def create_initial_admin(db, User):
    if User.query.filter_by(role='admin').first() is not None:
        return False
    username, email, password = required_admin_identity(email_required=True)
    if User.query.filter_by(username=username).first() or User.query.filter_by(email=email).first():
        raise ValueError('Username or email is already in use; no existing account was changed.')
    user = User(username=username, email=email, role='admin', password_hash=hash_password(password))
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise ValueError('Account creation conflicted with another operation; no credentials were changed.') from None
    return True
