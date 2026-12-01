
import cv2
import json
from pathlib import Path
from datetime import timedelta


PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRAME_DIR = PROJECT_ROOT / "data" / "frames"
FRAME_DIR.mkdir(parents=True, exist_ok=True)


def format_timestamp(seconds: float) -> str:
    """Convert seconds into HH:MM:SS.mmm format."""
    return str(timedelta(seconds=seconds))


def extract_video_frames(
    video_path: str,
    interval_seconds: float = 2.0,
    output_dir: str | None = None
) -> dict:
    """
    Extract timestamped frames from a video at fixed intervals.
    Save frame images and metadata for downstream analysis.
    """

    video_path = Path(video_path)

    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")

    if interval_seconds <= 0:
        raise ValueError("Frame interval must be greater than zero.")

    destination = Path(output_dir) if output_dir else FRAME_DIR
    destination.mkdir(parents=True, exist_ok=True)

    video_id = video_path.stem
    video_output_dir = destination / video_id
    video_output_dir.mkdir(parents=True, exist_ok=True)

    capture = cv2.VideoCapture(str(video_path))

    if not capture.isOpened():
        raise ValueError(f"Could not open video: {video_path}")

    fps = capture.get(cv2.CAP_PROP_FPS)
    total_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if fps <= 0 or total_frames <= 0:
        capture.release()
        raise ValueError("Video has invalid FPS or frame count.")

    duration = total_frames / fps
    frame_step = max(1, round(fps * interval_seconds))

    records = []
    frame_number = 0
    saved_count = 0

    try:
        while True:
            success, frame = capture.read()

            if not success:
                break

            if frame_number % frame_step == 0:
                timestamp_seconds = frame_number / fps
                timestamp = format_timestamp(timestamp_seconds)

                image_name = f"frame_{saved_count:06d}.jpg"
                image_path = video_output_dir / image_name

                if not cv2.imwrite(str(image_path), frame):
                    raise IOError(f"Could not save frame: {image_path}")

                records.append({
                    "frame_id": f"{video_id}_{saved_count:06d}",
                    "video_id": video_id,
                    "frame_number": frame_number,
                    "timestamp_seconds": round(timestamp_seconds, 3),
                    "timestamp": timestamp,
                    "image_path": str(image_path.resolve()),
                    "width": width,
                    "height": height
                })

                saved_count += 1

            frame_number += 1

    finally:
        capture.release()

    metadata = {
        "video_id": video_id,
        "source_video": str(video_path.resolve()),
        "fps": fps,
        "duration_seconds": round(duration, 2),
        "total_frames": total_frames,
        "resolution": f"{width}x{height}",
        "sampling_interval_seconds": interval_seconds,
        "extracted_frames": saved_count,
        "frames": records
    }

    metadata_path = video_output_dir / "frame_metadata.json"

    with metadata_path.open("w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)

    return metadata
