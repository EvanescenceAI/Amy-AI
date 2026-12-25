from sqlalchemy import CheckConstraint
from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import ForeignKey
from sqlalchemy import Index
from sqlalchemy import Integer
from sqlalchemy import Text
from sqlalchemy.orm import relationship

from memory.database import Base
from memory.time_utils import utc_now


class Chat(Base):
    __tablename__ = "chats"

    id = Column(Integer, primary_key=True)
    title = Column(Text, nullable=False)
    created = Column(DateTime, nullable=False, default=utc_now)

    messages = relationship(
        "Message",
        back_populates="chat",
        cascade="all, delete-orphan",
        order_by="Message.id",
    )


class Message(Base):
    __tablename__ = "messages"
    __table_args__ = (
        # History queries filter by chat and then order by message id.
        Index("ix_messages_chat_id_id", "chat_id", "id"),
    )

    id = Column(Integer, primary_key=True)
    chat_id = Column(
        Integer,
        ForeignKey("chats.id", ondelete="CASCADE"),
        nullable=False,
    )
    role = Column(Text, nullable=False)
    content = Column(Text, nullable=False)
    image_path = Column(Text, nullable=True)
    created = Column(DateTime, nullable=False, default=utc_now)

    chat = relationship("Chat", back_populates="messages")


class UserFact(Base):
    __tablename__ = "user_facts"
    __table_args__ = (
        CheckConstraint(
            "confidence BETWEEN 0 AND 100",
            name="ck_user_facts_confidence_range",
        ),
    )

    id = Column(Integer, primary_key=True)
    category = Column(Text, nullable=False)
    content = Column(Text, nullable=False)
    source = Column(Text, nullable=False, default="")
    confidence = Column(Integer, nullable=False, default=100)
    expires_at = Column(DateTime, nullable=True)
    updated = Column(DateTime, nullable=False, default=utc_now, onupdate=utc_now)
