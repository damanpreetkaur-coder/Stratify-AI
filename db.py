
import sqlite3
from pathlib import Path
from datetime import date, timedelta
from contextlib import contextmanager

DB_PATH = Path(__file__).with_name("stratify.db")


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

@contextmanager
def connect():
    """Create a safe database connection and close it afterwards."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# --------------------------------------------------
# VALIDATION HELPERS
# --------------------------------------------------

def validate_name(name):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Name cannot be empty.")
    return name.strip()


def validate_date(value):
    try:
        return date.fromisoformat(str(value))
    except (ValueError, TypeError):
        raise ValueError("Please provide a valid date in YYYY-MM-DD format.")


def validate_rating(value, field):
    value = int(value)
    if not 1 <= value <= 5:
        raise ValueError(f"{field} must be between 1 and 5.")
    return value


def validate_progress(progress):
    progress = int(progress)
    if not 0 <= progress <= 100:
        raise ValueError("Progress must be between 0 and 100.")
    return progress


# --------------------------------------------------
# DATABASE INITIALISATION AND MIGRATION
# --------------------------------------------------

def init_db():
    """Create tables and safely upgrade existing databases."""

    with connect() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                exam_date TEXT NOT NULL,
                daily_hours REAL NOT NULL DEFAULT 2
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                importance INTEGER NOT NULL DEFAULT 3,
                difficulty INTEGER NOT NULL DEFAULT 3,
                confidence INTEGER NOT NULL DEFAULT 2,
                progress INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY(subject_id)
                    REFERENCES subjects(id) ON DELETE CASCADE
            )
        """)

        # Safely add new columns to existing topic tables.
        existing_columns = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(topics)")
        }

        new_columns = {
            "last_revised": "TEXT",
            "revision_count": "INTEGER NOT NULL DEFAULT 0",
            "next_revision_date": "TEXT"
        }

        for column, definition in new_columns.items():
            if column not in existing_columns:
                conn.execute(
                    f"ALTER TABLE topics ADD COLUMN {column} {definition}"
                )

        # Store actual study activity.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS study_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic_id INTEGER NOT NULL,
                studied_on TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL,
                session_type TEXT NOT NULL DEFAULT 'study'
                    CHECK(session_type IN ('study', 'revision', 'practice')),
                confidence_after INTEGER,
                notes TEXT DEFAULT '',
                FOREIGN KEY(topic_id)
                    REFERENCES topics(id) ON DELETE CASCADE,
                CHECK(duration_minutes > 0),
                CHECK(
                    confidence_after IS NULL
                    OR confidence_after BETWEEN 1 AND 5
                )
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_sessions_topic
            ON study_sessions(topic_id)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_sessions_date
            ON study_sessions(studied_on)
        """)


# --------------------------------------------------
# SUBJECT OPERATIONS
# --------------------------------------------------

def get_subjects():
    with connect() as conn:
        return conn.execute("""
            SELECT *
            FROM subjects
            ORDER BY exam_date
        """).fetchall()


def add_subject(name, exam_date, daily_hours):
    name = validate_name(name)
    exam_date = validate_date(exam_date)
    daily_hours = float(daily_hours)

    if not 0 < daily_hours <= 24:
        raise ValueError("Daily study hours must be greater than 0 and at most 24.")

    with connect() as conn:
        conn.execute("""
            INSERT INTO subjects(name, exam_date, daily_hours)
            VALUES (?, ?, ?)
        """, (name, exam_date.isoformat(), daily_hours))


def delete_subject(sid):
    with connect() as conn:
        conn.execute(
            "DELETE FROM subjects WHERE id = ?",
            (int(sid),)
        )


def update_subject(sid, name, exam_date, daily_hours):
    name = validate_name(name)
    exam_date = validate_date(exam_date)
    daily_hours = float(daily_hours)

    if not 0 < daily_hours <= 24:
        raise ValueError("Daily study hours must be greater than 0 and at most 24.")

    with connect() as conn:
        cursor = conn.execute("""
            UPDATE subjects
            SET name = ?, exam_date = ?, daily_hours = ?
            WHERE id = ?
        """, (name, exam_date.isoformat(), daily_hours, int(sid)))

        return cursor.rowcount > 0


# --------------------------------------------------
# TOPIC OPERATIONS
# --------------------------------------------------

def get_topics(sid=None):
    with connect() as conn:

        if sid is None:
            return conn.execute("""
                SELECT
                    t.*,
                    s.name AS subject_name,
                    s.exam_date,
                    s.daily_hours
                FROM topics t
                JOIN subjects s ON s.id = t.subject_id
                ORDER BY s.exam_date
            """).fetchall()

        return conn.execute("""
            SELECT *
            FROM topics
            WHERE subject_id = ?
            ORDER BY importance DESC
        """, (int(sid),)).fetchall()


def add_topic(sid, name, importance, difficulty, confidence, progress):
    name = validate_name(name)
    importance = validate_rating(importance, "Importance")
    difficulty = validate_rating(difficulty, "Difficulty")
    confidence = validate_rating(confidence, "Confidence")
    progress = validate_progress(progress)

    with connect() as conn:
        cursor = conn.execute("""
            INSERT INTO topics(
                subject_id, name, importance,
                difficulty, confidence, progress
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            int(sid), name, importance,
            difficulty, confidence, progress
        ))

        return cursor.lastrowid


def update_topic(tid, progress, importance, difficulty, confidence):
    progress = validate_progress(progress)
    importance = validate_rating(importance, "Importance")
    difficulty = validate_rating(difficulty, "Difficulty")
    confidence = validate_rating(confidence, "Confidence")

    with connect() as conn:
        cursor = conn.execute("""
            UPDATE topics
            SET progress = ?,
                importance = ?,
                difficulty = ?,
                confidence = ?
            WHERE id = ?
        """, (
            progress, importance, difficulty,
            confidence, int(tid)
        ))

        return cursor.rowcount > 0


def delete_topic(tid):
    with connect() as conn:
        conn.execute(
            "DELETE FROM topics WHERE id = ?",
            (int(tid),)
        )


# --------------------------------------------------
# REVISION MANAGEMENT
# --------------------------------------------------

def record_revision(tid, confidence_after=None):
    """Record a revision and schedule the next revision."""

    today = date.today()

    if confidence_after is not None:
        confidence_after = validate_rating(
            confidence_after, "Confidence"
        )

    with connect() as conn:

        topic = conn.execute("""
            SELECT revision_count
            FROM topics
            WHERE id = ?
        """, (int(tid),)).fetchone()

        if topic is None:
            raise ValueError("Topic not found.")

        new_count = int(topic["revision_count"]) + 1

        # A simple confidence-based revision interval.
        confidence = confidence_after if confidence_after is not None else 3

        intervals = {
            1: 1,
            2: 2,
            3: 4,
            4: 7,
            5: 14
        }

        next_date = today + timedelta(days=intervals[confidence])

        conn.execute("""
            UPDATE topics
            SET last_revised = ?,
                revision_count = ?,
                next_revision_date = ?,
                confidence = COALESCE(?, confidence)
            WHERE id = ?
        """, (
            today.isoformat(),
            new_count,
            next_date.isoformat(),
            confidence_after,
            int(tid)
        ))

        return next_date


def get_revision_topics():
    """Return topics whose revision date is due or overdue."""

    today = date.today().isoformat()

    with connect() as conn:
        return conn.execute("""
            SELECT
                t.*,
                s.name AS subject_name,
                s.exam_date
            FROM topics t
            JOIN subjects s ON s.id = t.subject_id
            WHERE t.next_revision_date IS NOT NULL
              AND t.next_revision_date <= ?
            ORDER BY t.next_revision_date
        """, (today,)).fetchall()


# --------------------------------------------------
# STUDY SESSION MANAGEMENT
# --------------------------------------------------

def add_study_session(
    tid,
    duration_minutes,
    session_type="study",
    confidence_after=None,
    notes=""
):
    """Record a study, revision or practice session."""

    duration_minutes = int(duration_minutes)

    if duration_minutes <= 0:
        raise ValueError("Session duration must be greater than zero.")

    if session_type not in ("study", "revision", "practice"):
        raise ValueError("Invalid session type.")

    if confidence_after is not None:
        confidence_after = validate_rating(
            confidence_after, "Confidence"
        )

    if not isinstance(notes, str):
        raise ValueError("Notes must be text.")

    today = date.today()

    with connect() as conn:

        topic = conn.execute("""
            SELECT revision_count
            FROM topics
            WHERE id = ?
        """, (int(tid),)).fetchone()

        if topic is None:
            raise ValueError("Topic not found.")

        cursor = conn.execute("""
            INSERT INTO study_sessions(
                topic_id, studied_on, duration_minutes,
                session_type, confidence_after, notes
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            int(tid),
            today.isoformat(),
            duration_minutes,
            session_type,
            confidence_after,
            notes.strip()
        ))

        if session_type == "revision":
            new_count = int(topic["revision_count"]) + 1
            confidence = confidence_after if confidence_after is not None else 3

            intervals = {1: 1, 2: 2, 3: 4, 4: 7, 5: 14}
            next_date = today + timedelta(days=intervals[confidence])

            conn.execute("""
                UPDATE topics
                SET last_revised = ?,
                    revision_count = ?,
                    next_revision_date = ?,
                    confidence = COALESCE(?, confidence)
                WHERE id = ?
            """, (
                today.isoformat(),
                new_count,
                next_date.isoformat(),
                confidence_after,
                int(tid)
            ))

        elif confidence_after is not None:
            conn.execute("""
                UPDATE topics
                SET confidence = ?
                WHERE id = ?
            """, (confidence_after, int(tid)))

        return cursor.lastrowid


def get_study_sessions(topic_id=None, start_date=None, end_date=None):
    """Retrieve study history, optionally filtered by topic and dates."""

    query = """
        SELECT
            ss.*,
            t.name AS topic_name,
            s.name AS subject_name
        FROM study_sessions ss
        JOIN topics t ON t.id = ss.topic_id
        JOIN subjects s ON s.id = t.subject_id
        WHERE 1 = 1
    """

    params = []

    if topic_id is not None:
        query += " AND ss.topic_id = ?"
        params.append(int(topic_id))

    if start_date is not None:
        query += " AND ss.studied_on >= ?"
        params.append(validate_date(start_date).isoformat())

    if end_date is not None:
        query += " AND ss.studied_on <= ?"
        params.append(validate_date(end_date).isoformat())

    query += " ORDER BY ss.studied_on DESC, ss.id DESC"

    with connect() as conn:
        return conn.execute(query, params).fetchall()


def get_total_study_minutes():
    with connect() as conn:
        result = conn.execute("""
            SELECT COALESCE(SUM(duration_minutes), 0) AS total
            FROM study_sessions
        """).fetchone()

        return int(result["total"])
