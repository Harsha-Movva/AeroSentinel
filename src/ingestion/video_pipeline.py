
import json
from collections import Counter
from pathlib import Path

from src.ingestion.video_processor import extract_video_frames
from src.perception.object_detector import ObjectDetector
from src.memory.database import save_video_analysis


def process_video(
    video_path: str,
    interval_seconds: float = 2.0,
    confidence: float = 0.35
) -> dict:
    """
    Extract timestamped frames and run YOLO object detection.
    Store results in SQLite and retain a JSON analysis report.
    """

    metadata = extract_video_frames(
        video_path=video_path,
        interval_seconds=interval_seconds
    )

    detector = ObjectDetector(confidence=confidence)

    analyzed_frames = []
    object_counts = Counter()

    total_frames = len(metadata["frames"])

    for index, frame in enumerate(metadata["frames"], start=1):
        detections = detector.track(frame["image_path"])

        for detection in detections:
            object_counts[detection["label"]] += 1

        analyzed_frames.append({
            **frame,
            "detections": detections,
            "object_count": len(detections)
        })

        print(
            f"Analyzed frame {index}/{total_frames} "
            f"at {frame['timestamp']}: "
            f"{len(detections)} objects"
        )

    result = {
        "video_id": metadata["video_id"],
        "source_video": metadata["source_video"],
        "duration_seconds": metadata["duration_seconds"],
        "sampling_interval_seconds": interval_seconds,
        "total_extracted_frames": total_frames,
        "total_analyzed_frames": len(analyzed_frames),
        "total_detections": sum(object_counts.values()),
        "object_counts": dict(object_counts),
        "frames": analyzed_frames
    }

    output_dir = (
        Path(analyzed_frames[0]["image_path"]).parent
        if analyzed_frames
        else Path(__file__).resolve().parents[2] / "data" / "frames"
    )

    # Save video, frames and detections in SQLite
    save_video_analysis(result)

    # Retain the JSON analysis report
    output_path = output_dir / "analysis_results.json"
    result["results_file"] = str(output_path.resolve())

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(result, file, indent=4)

    print("\nVideo analysis completed.")
    print("Total frames:", total_frames)
    print("Total detections:", result["total_detections"])
    print("Object counts:", dict(object_counts))
    print("Results saved to:", output_path)

    return result
