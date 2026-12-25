from sqlalchemy import case, func
from memory.database import SessionLocal, init_db
from memory.models import Chat, Message

DEFAULT_TITLE = "محادثة جديدة"


def _title_or_default(title):
    if title and str(title).strip():
        return str(title).strip()
    return DEFAULT_TITLE


def create_chat(title=None):
    db = SessionLocal()
    try:
        chat = Chat(title=_title_or_default(title))
        db.add(chat)
        db.commit()
        db.refresh(chat)
        return chat.id
    finally:
        db.close()


def save_message(chat_id, role, content, image_path=None):
    db = SessionLocal()
    try:
        message = Message(
            chat_id=chat_id,
            role=role,
            content=str(content),
            image_path=image_path,
        )
        db.add(message)
        db.commit()
    finally:
        db.close()


def get_messages(chat_id, limit=100):
    """Return up to `limit` messages as [(role, content)] in chronological order."""
    db = SessionLocal()
    try:
        rows = (
            db.query(Message)
            .filter(Message.chat_id == chat_id)
            .order_by(Message.id.desc())
            .limit(limit)
            .all()
        )
        rows.reverse()
        return [(m.role, m.content) for m in rows]
    finally:
        db.close()


def get_messages_full(chat_id, limit=100):
    """Return up to `limit` messages as [(role, content, image_path)] in
    chronological order. ``image_path`` is None for text-only messages."""
    db = SessionLocal()
    try:
        rows = (
            db.query(Message)
            .filter(Message.chat_id == chat_id)
            .order_by(Message.id.desc())
            .limit(limit)
            .all()
        )
        rows.reverse()
        return [(m.role, m.content, m.image_path) for m in rows]
    finally:
        db.close()


def get_chats(limit=100):
    """Return recent chats as [(id, title)], most recently active first."""
    db = SessionLocal()
    try:
        last_id = (
            db.query(Message.chat_id, func.max(Message.id).label("last_id"))
            .group_by(Message.chat_id)
            .subquery()
        )
        rows = (
            db.query(Chat)
            .outerjoin(last_id, Chat.id == last_id.c.chat_id)
            .order_by(
                case((last_id.c.last_id.is_(None), 1), else_=0),
                last_id.c.last_id.desc(),
                Chat.id.desc(),
            )
            .limit(limit)
            .all()
        )
        return [(c.id, _title_or_default(c.title)) for c in rows]
    finally:
        db.close()


def update_chat_title(chat_id, title):
    db = SessionLocal()
    try:
        chat = db.query(Chat).filter(Chat.id == chat_id).first()
        if chat:
            chat.title = _title_or_default(title)
            db.commit()
    finally:
        db.close()


def delete_chat(chat_id):
    """Delete a chat and all its messages. Returns True if a chat was deleted."""
    db = SessionLocal()
    try:
        chat = db.query(Chat).filter(Chat.id == chat_id).first()
        if chat is None:
            return False
        db.delete(chat)
        db.commit()
        return True
    finally:
        db.close()


# Make sure the tables exist (safe to run repeatedly).
init_db()




