
# AeroSentinel — Testing and Quality Assurance

## 1. Testing Objectives

Testing is performed to verify that the major AeroSentinel components work correctly, that the system handles different input conditions, and that security alerts and investigation results are consistent with available evidence.

## 2. Test Environment

| Item | Configuration |
|---|---|
| Operating System | Windows |
| Language | Python 3.12 |
| Testing Framework | Pytest |
| Video Processing | OpenCV |
| Object Detection | YOLO11n |
| Object Tracking | ByteTrack |
| Database | SQLite |
| Dashboard | Streamlit |

## 3. Functional Test Scenarios

| Test ID | Component | Scenario | Expected Result |
|---|---|---|---|
| TC-01 | Video ingestion | Process a valid MP4 file | Frames extracted with timestamps |
| TC-02 | Video ingestion | Process an invalid video path | Clear error is reported |
| TC-03 | Object detection | Detect objects in a valid frame | Object labels and confidence returned |
| TC-04 | Object tracking | Track objects across sampled frames | Tracking IDs assigned |
| TC-05 | Frame indexing | Store analyzed video | Metadata and detections saved in SQLite |
| TC-06 | Frame search | Search for a vehicle class | Matching indexed detections returned |
| TC-07 | Telemetry | Enter a restricted zone | High-severity alert generated |
| TC-08 | Telemetry | Battery reaches 20% or lower | Low-battery alert generated |
| TC-09 | Telemetry | Speed exceeds configured limit | Speed alert generated |
| TC-10 | Telemetry | Drone remains in one zone at low speed | Loitering alert evaluated |
| TC-11 | Investigation | Alert timestamp matches indexed frames | Relevant frames retrieved |
| TC-12 | AI analyst | Ask for object statistics | Analyst retrieves statistics using tools |
| TC-13 | Tracking evaluator | Evaluate detections with missing IDs | Coverage calculated correctly |
| TC-14 | Tracking evaluator | Evaluate empty input | Zero-safe result returned |

## 4. Moving-Video Experiment

### Input

- File: `test2.mp4`
- Duration: 51.05 seconds
- Frame rate: approximately 29.97 FPS
- Total source frames: 1,530
- Sampling interval: 2 seconds

### Observed Results

| Metric | Result |
|---|---:|
| Analyzed frames | 26 |
| Total detections | 53 |
| Bus detections | 7 |
| Car detections | 15 |
| Motorcycle detections | 15 |
| Person detections | 16 |
| Detections assigned tracking IDs | 53 |
| Unique tracked IDs | 25 |
| Repeated tracks | 18 |
| Longest observed track | 7 sampled frames |

### Interpretation

The detector identified four object classes in the moving-video experiment. All 53 detections received tracking IDs.

The bus maintained one ID across seven consecutive sampled frames. Other object identities were less consistent when objects disappeared and reappeared.

The 100% tracking-ID coverage represents assignment coverage, not identity accuracy. Ground-truth annotations and identity-switch measurements are required for a formal tracking accuracy evaluation.

## 5. Automated Test Results

The project test suite was executed using:

```powershell
python -m pytest tests/ -v
```

Observed result:

- Total tests passed: 9
- Failed tests: 0

The automated tests cover telemetry rules, alert investigation, and tracking evaluation.

## 6. Dynamic and Emergency Scenarios

The following conditions are included in the rule-engine and investigation testing scope:

- Restricted-zone entry.
- Battery at or below the configured threshold.
- Excessive drone speed.
- Prolonged low-speed presence within one zone.
- Alerts with matching video timestamps.
- Alerts without matching indexed video evidence.
- Missing tracking IDs.
- Empty tracking input.

## 7. Known Limitations

- Two-second frame sampling may miss brief events.
- Sparse sampled frames limit tracking continuity.
- Detection performance depends on lighting, camera angle, and image quality.
- Tracking-ID coverage does not measure identity correctness.
- Telemetry is simulated.
- Real-world drone integration has not been validated.
- Alert investigation currently uses timestamp-based matching rather than complete geospatial and visual event correlation.

## 8. Future Testing Improvements

- Compare tracking results against manually annotated ground truth.
- Measure ID switches and standard tracking metrics such as IDF1 and HOTA.
- Test with multiple videos and different environmental conditions.
- Evaluate inference latency and processing throughput.
- Test simultaneous video and telemetry processing.
- Add end-to-end tests for the dashboard and AI analyst.
- Test failure recovery and malformed telemetry inputs.
