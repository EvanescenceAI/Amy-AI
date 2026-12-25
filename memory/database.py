from pathlib import Path

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

# Absolute path so the DB location never depends on the current working directory.
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "memory" / "amy.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)


@event.listens_for(engine, "connect")
def _enable_sqlite_foreign_keys(dbapi_connection, _connection_record):
    """SQLite leaves foreign-key enforcement disabled unless enabled per connection."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)

Base = declarative_base()


def init_db():
    """Import the models (registers tables) and create any missing tables."""
    from memory import models as _models  # noqa: F401
    Base.metadata.create_all(bind=engine)
    _migrate()


def _table_columns(conn, table):
    return {
        row[1]: row
        for row in conn.exec_driver_sql(f"PRAGMA table_info({table})").fetchall()
    }


def _schema_needs_rebuild(conn):
    required = {
        "chats": {"title", "created"},
        "messages": {"chat_id", "role", "content", "created", "image_path"},
        "user_facts": {
            "category", "content", "source", "confidence", "updated", "expires_at"
        },
    }
    columns = {table: _table_columns(conn, table) for table in required}

    for table, names in required.items():
        if not names.issubset(columns[table]):
            return True

    not_null = {
        "chats": ("title", "created"),
        "messages": ("chat_id", "role", "content", "created"),
        "user_facts": ("category", "content", "source", "confidence", "updated"),
    }
    for table, names in not_null.items():
        if any(columns[table][name][3] != 1 for name in names):
            return True

    foreign_keys = conn.exec_driver_sql("PRAGMA foreign_key_list(messages)").fetchall()
    has_cascade = any(
        row[2] == "chats"
        and row[3] == "chat_id"
        and row[4] == "id"
        and str(row[6]).upper() == "CASCADE"
        for row in foreign_keys
    )
    if not has_cascade:
        return True

    facts_sql = conn.execute(
        text("SELECT sql FROM sqlite_master WHERE type='table' AND name='user_facts'")
    ).scalar() or ""
    return "confidence between 0 and 100" not in " ".join(facts_sql.lower().split())


def _validate_legacy_data(conn):
    required = {
        "chats": ("title", "created"),
        "messages": ("chat_id", "role", "content", "created"),
        "user_facts": ("category", "content", "source", "confidence", "updated"),
    }
    problems = []
    for table, columns in required.items():
        for column in columns:
            count = conn.execute(
                text(f'SELECT COUNT(*) FROM "{table}" WHERE "{column}" IS NULL')
            ).scalar_one()
            if count:
                problems.append(f"{table}.{column} has {count} NULL row(s)")

    invalid_confidence = conn.execute(text(
        "SELECT COUNT(*) FROM user_facts WHERE confidence < 0 OR confidence > 100"
    )).scalar_one()
    if invalid_confidence:
        problems.append(f"user_facts.confidence has {invalid_confidence} out-of-range row(s)")

    orphaned_messages = conn.execute(text(
        "SELECT COUNT(*) FROM messages AS m "
        "LEFT JOIN chats AS c ON c.id = m.chat_id "
        "WHERE c.id IS NULL"
    )).scalar_one()
    if orphaned_messages:
        problems.append(f"messages has {orphaned_messages} row(s) without a chat")

    if problems:
        raise RuntimeError(
            "Cannot safely migrate the AmyAI database; no data was changed. "
            + "; ".join(problems)
        )

    # Rebuilding these tables must not silently discard custom columns.
    expected_columns = {
        "chats": {"id", "title", "created"},
        "messages": {"id", "chat_id", "role", "content", "image_path", "created"},
        "user_facts": {
            "id", "category", "content", "source", "confidence", "expires_at", "updated"
        },
    }
    for table, expected in expected_columns.items():
        actual = set(_table_columns(conn, table))
        if actual != expected:
            raise RuntimeError(
                f"Cannot safely migrate {table}: found unexpected database columns. "
                "No data was changed."
            )

    if conn.exec_driver_sql("PRAGMA foreign_key_check").fetchall():
        raise RuntimeError(
            "Cannot safely migrate the AmyAI database because foreign-key violations "
            "already exist. No data was changed."
        )


def _rebuild_legacy_tables(conn):
    """Rebuild old SQLite tables to add constraints while preserving their rows."""
    stale = conn.execute(text(
        "SELECT name FROM sqlite_master WHERE type='table' "
        "AND name IN ('chats_new', 'messages_new', 'user_facts_new')"
    )).fetchall()
    if stale:
        raise RuntimeError(
            "Temporary migration tables already exist; inspect the database before retrying."
        )

    conn.exec_driver_sql("""
        CREATE TABLE chats_new (
            id INTEGER NOT NULL PRIMARY KEY,
            title TEXT NOT NULL,
            created DATETIME NOT NULL
        )
    """)
    conn.exec_driver_sql("""
        CREATE TABLE messages_new (
            id INTEGER NOT NULL PRIMARY KEY,
            chat_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            image_path TEXT,
            created DATETIME NOT NULL,
            FOREIGN KEY(chat_id) REFERENCES chats_new (id) ON DELETE CASCADE
        )
    """)
    conn.exec_driver_sql("""
        CREATE TABLE user_facts_new (
            id INTEGER NOT NULL PRIMARY KEY,
            category TEXT NOT NULL,
            content TEXT NOT NULL,
            source TEXT NOT NULL,
            confidence INTEGER NOT NULL,
            expires_at DATETIME,
            updated DATETIME NOT NULL,
            CONSTRAINT ck_user_facts_confidence_range
                CHECK (confidence BETWEEN 0 AND 100)
        )
    """)

    conn.exec_driver_sql(
        "INSERT INTO chats_new (id, title, created) "
        "SELECT id, title, created FROM chats"
    )
    conn.exec_driver_sql(
        "INSERT INTO messages_new (id, chat_id, role, content, image_path, created) "
        "SELECT id, chat_id, role, content, image_path, created FROM messages"
    )
    conn.exec_driver_sql(
        "INSERT INTO user_facts_new "
        "(id, category, content, source, confidence, expires_at, updated) "
        "SELECT id, category, content, source, confidence, expires_at, updated "
        "FROM user_facts"
    )

    # Drop child tables first. The replacement message table already points to
    # chats_new, so the old tables can be removed without breaking references.
    conn.exec_driver_sql("DROP TABLE messages")
    conn.exec_driver_sql("DROP TABLE user_facts")
    conn.exec_driver_sql("DROP TABLE chats")
    conn.exec_driver_sql("ALTER TABLE chats_new RENAME TO chats")
    conn.exec_driver_sql("ALTER TABLE messages_new RENAME TO messages")
    conn.exec_driver_sql("ALTER TABLE user_facts_new RENAME TO user_facts")


def _migrate():
    """Upgrade the existing SQLite schema without discarding stored data."""
    with engine.connect() as conn:
        # Start a real SQLite transaction before any DDL so a failed migration
        # rolls back as one unit, including table creation and renames.
        conn.exec_driver_sql("BEGIN IMMEDIATE")
        try:
            rows = conn.exec_driver_sql("PRAGMA table_info(messages)").fetchall()
            cols = {row[1] for row in rows}
            if rows and "image_path" not in cols:
                conn.exec_driver_sql("ALTER TABLE messages ADD COLUMN image_path TEXT")

            if _schema_needs_rebuild(conn):
                _validate_legacy_data(conn)
                _rebuild_legacy_tables(conn)

            conn.exec_driver_sql(
                "CREATE INDEX IF NOT EXISTS ix_messages_chat_id_id "
                "ON messages (chat_id, id)"
            )
            violations = conn.exec_driver_sql("PRAGMA foreign_key_check").fetchall()
            if violations:
                raise RuntimeError(
                    "Database migration produced foreign-key violations; rolling back."
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise


