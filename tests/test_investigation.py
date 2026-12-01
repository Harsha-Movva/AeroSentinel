
from src.intelligence.investigation import investigate_alert


def test_investigate_alert_retrieves_matching_frames():
    alert = {
        "alert_id": "TEST-001",
        "evidence": {
            "elapsed_seconds": 4
        }
    }

    result = investigate_alert(
        alert=alert,
        video_id="aerosentinel_test",
        window_seconds=2
    )

    assert result["status"] == "EVIDENCE_FOUND"
    assert result["frame_count"] == 3

    timestamps = [
        frame["timestamp_seconds"]
        for frame in result["frames"]
    ]

    assert timestamps == [2.0, 4.0, 6.0]
