from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.database_ops.app_user import db_create_app_user, db_read_app_user_by_clerk_id
from app.models.app_user import AppUser


def resolve_app_user(db: Session, clerk_user_id: str, timezone: str) -> AppUser:
    """The user's row, made with `timezone` at the first sight of `clerk_user_id`. The stored
    zone of a row that exists is left as it is."""
    user = db_read_app_user_by_clerk_id(db, clerk_user_id)
    if user is not None:
        return user
    try:
        return db_create_app_user(db, clerk_user_id, timezone)
    except IntegrityError:
        # Concurrent first-sight request already created it — fall back to reading it.
        db.rollback()
        user = db_read_app_user_by_clerk_id(db, clerk_user_id)
        assert user is not None, "IntegrityError on clerk_user_id implies a row exists"
        return user
