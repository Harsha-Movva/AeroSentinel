
from src.perception.tracking_evaluator import evaluate_tracking


def test_tracking_id_coverage():
    frames = [
        {
            "timestamp": "0:00:00",
            "detections": [
                {"label": "person", "track_id": 1},
                {"label": "car", "track_id": 2}
            ]
        },
        {
            "timestamp": "0:00:02",
            "detections": [
                {"label": "person", "track_id": 1}
            ]
        }
    ]

    result = evaluate_tracking(frames)

    assert result["total_detections"] == 3
    assert result["detections_with_track_ids"] == 3
    assert result["tracking_id_coverage_percent"] == 100.0


def test_repeated_track_detection():
    frames = [
        {"timestamp": "0:00:00", "detections": [
            {"label": "person", "track_id": 1}
        ]},
        {"timestamp": "0:00:02", "detections": [
            {"label": "person", "track_id": 1}
        ]}
    ]

    result = evaluate_tracking(frames)

    assert result["unique_tracked_objects"] == 1
    assert result["repeated_tracks"] == 1
    assert result["longest_track_appearances"] == 2


def test_missing_tracking_ids():
    frames = [
        {"timestamp": "0:00:00", "detections": [
            {"label": "person", "track_id": None},
            {"label": "car", "track_id": 2}
        ]}
    ]

    result = evaluate_tracking(frames)

    assert result["total_detections"] == 2
    assert result["detections_with_track_ids"] == 1
    assert result["tracking_id_coverage_percent"] == 50.0


def test_empty_frames():
    result = evaluate_tracking([])

    assert result["total_detections"] == 0
    assert result["unique_tracked_objects"] == 0
    assert result["tracking_id_coverage_percent"] == 0
