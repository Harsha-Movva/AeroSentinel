
from collections import defaultdict


def evaluate_tracking(frames: list[dict]) -> dict:
    tracks = defaultdict(list)
    total_detections = 0
    detections_with_ids = 0
    class_counts = defaultdict(int)

    for frame in frames:
        timestamp = frame.get("timestamp")

        for detection in frame.get("detections", []):
            total_detections += 1
            label = detection.get("label", "unknown")
            track_id = detection.get("track_id")

            class_counts[label] += 1

            if track_id is not None:
                detections_with_ids += 1
                tracks[(label, track_id)].append(timestamp)

    track_details = []

    for (label, track_id), timestamps in tracks.items():
        track_details.append({
            "label": label,
            "track_id": track_id,
            "appearances": len(timestamps),
            "timestamps": timestamps
        })

    track_details.sort(
        key=lambda item: item["appearances"],
        reverse=True
    )

    repeated_tracks = sum(
        1 for track in track_details
        if track["appearances"] > 1
    )

    return {
        "total_detections": total_detections,
        "detections_with_track_ids": detections_with_ids,
        "tracking_id_coverage_percent": (
            round(detections_with_ids / total_detections * 100, 2)
            if total_detections else 0
        ),
        "unique_tracked_objects": len(track_details),
        "repeated_tracks": repeated_tracks,
        "longest_track_appearances": max(
            (track["appearances"] for track in track_details),
            default=0
        ),
        "class_detection_counts": dict(class_counts),
        "tracks": track_details
    }
