
import sqlite3
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "data" / "aerosentinel.db"


def get_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection



def initialize_database():
    with get_connection() as connection:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS videos (
                video_id TEXT PRIMARY KEY,
                source_video TEXT NOT NULL,
                duration_seconds REAL,
                sampling_interval_seconds REAL,
                total_frames INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS frames (
                frame_id TEXT PRIMARY KEY,
                video_id TEXT NOT NULL,
                frame_number INTEGER NOT NULL,
                timestamp_seconds REAL NOT NULL,
                timestamp TEXT NOT NULL,
                image_path TEXT NOT NULL,
                width INTEGER,
                height INTEGER,
                FOREIGN KEY(video_id)
                    REFERENCES videos(video_id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                frame_id TEXT NOT NULL,
                label TEXT NOT NULL,
                confidence REAL NOT NULL,
                track_id INTEGER,
                x1 REAL,
                y1 REAL,
                x2 REAL,
                y2 REAL,
                FOREIGN KEY(frame_id)
                    REFERENCES frames(frame_id)
                    ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_frames_video
                ON frames(video_id);

            CREATE INDEX IF NOT EXISTS idx_frames_timestamp
                ON frames(timestamp_seconds);

            CREATE INDEX IF NOT EXISTS idx_detections_label
                ON detections(label);

            CREATE INDEX IF NOT EXISTS idx_detections_frame
                ON detections(frame_id);
        """)

        # Safely migrate existing databases
        columns = [
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(detections)"
            ).fetchall()
        ]

        if "track_id" not in columns:
            connection.execute(
                "ALTER TABLE detections ADD COLUMN track_id INTEGER"
            )


def save_video_analysis(result: dict):
    initialize_database()

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO videos (
                video_id,
                source_video,
                duration_seconds,
                sampling_interval_seconds,
                total_frames
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(video_id) DO UPDATE SET
                source_video = excluded.source_video,
                duration_seconds = excluded.duration_seconds,
                sampling_interval_seconds =
                    excluded.sampling_interval_seconds,
                total_frames = excluded.total_frames
        """, (
            result["video_id"],
            result["source_video"],
            result["duration_seconds"],
            result["sampling_interval_seconds"],
            result["total_analyzed_frames"]
        ))

        for frame in result["frames"]:
            connection.execute("""
                INSERT INTO frames (
                    frame_id,
                    video_id,
                    frame_number,
                    timestamp_seconds,
                    timestamp,
                    image_path,
                    width,
                    height
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(frame_id) DO UPDATE SET
                    image_path = excluded.image_path,
                    timestamp_seconds = excluded.timestamp_seconds,
                    timestamp = excluded.timestamp
            """, (
                frame["frame_id"],
                result["video_id"],
                frame["frame_number"],
                frame["timestamp_seconds"],
                frame["timestamp"],
                frame["image_path"],
                frame["width"],
                frame["height"]
            ))

            # Remove old detections for this frame
            connection.execute(
                "DELETE FROM detections WHERE frame_id = ?",
                (frame["frame_id"],)
            )

            # Save new detections with tracking IDs
            for detection in frame["detections"]:
                x1, y1, x2, y2 = detection["bbox"]

                connection.execute("""
                    INSERT INTO detections (
                        frame_id,
                        label,
                        confidence,
                        track_id,
                        x1,
                        y1,
                        x2,
                        y2
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    frame["frame_id"],
                    detection["label"],
                    detection["confidence"],
                    detection.get("track_id"),
                    x1,
                    y1,
                    x2,
                    y2
                ))
def get_database_stats():
    """Return database totals and object detection statistics."""

    with get_connection() as connection:
        videos = connection.execute(
            "SELECT COUNT(*) FROM videos"
        ).fetchone()[0]

        frames = connection.execute(
            "SELECT COUNT(*) FROM frames"
        ).fetchone()[0]

        detections = connection.execute(
            "SELECT COUNT(*) FROM detections"
        ).fetchone()[0]

        rows = connection.execute(
            """
            SELECT label, COUNT(*) AS count
            FROM detections
            GROUP BY label
            ORDER BY count DESC
            """
        ).fetchall()

    return {
        "videos": videos,
        "frames": frames,
        "detections": detections,
        "object_counts": {
            row["label"]: row["count"] for row in rows
        }
    }