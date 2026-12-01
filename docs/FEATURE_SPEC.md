
# AeroSentinel — Feature Specification

## 1. Project Overview

AeroSentinel is an AI-powered drone security analyst designed for monitoring properties using simulated drone video and telemetry data.

The system processes video frames, detects and tracks objects, indexes visual evidence, monitors telemetry conditions, and generates security alerts. A tool-using AI analyst provides natural-language answers based on the available evidence.

## 2. Problem Statement

Drone monitoring systems can generate large amounts of video and telemetry data. Manually reviewing this information makes it difficult to identify security events, retrieve historical evidence, and understand what happened at a particular time.

AeroSentinel aims to reduce this effort through automated perception, structured memory, rule-based alerting, and AI-assisted investigation.

## 3. Key Requirements

### Requirement 1 — Video Perception and Object Tracking

- Accept recorded video as input.
- Extract timestamped frames at a configurable interval.
- Detect objects using YOLO.
- Track detected objects across sampled frames using ByteTrack.
- Store object labels, confidence scores, bounding boxes, and tracking IDs.

### Requirement 2 — Persistent Memory and Security Monitoring

- Store video metadata, frames, and detections in SQLite.
- Support searches by object class and timestamp.
- Process simulated drone telemetry.
- Detect restricted-zone entry, low battery, excessive speed, and loitering.
- Generate alerts with severity, evidence, and recommended actions.

### Requirement 3 — AI-Based Investigation and Interaction

- Provide an AI analyst that can call project tools.
- Retrieve video summaries, tracking information, telemetry, and alerts.
- Investigate security alerts against indexed video frames.
- Answer questions using retrieved project evidence.
- Distinguish observed facts from assumptions and missing evidence.

## 4. Main Users

- Property security operators.
- Drone monitoring teams.
- Security analysts reviewing historical events.

## 5. System Inputs

- MP4 video recordings.
- Simulated GPS coordinates.
- Altitude and speed measurements.
- Battery percentage.
- Simulated property-zone information.

## 6. System Outputs

- Timestamped video-frame index.
- Object detection and tracking records.
- Annotated video frames.
- Telemetry-based security alerts.
- Historical search results.
- AI-generated investigation summaries.

## 7. Success Criteria

- Video frames are extracted with timestamps.
- Detected objects are indexed with their confidence and bounding-box information.
- Tracking IDs are assigned to detected objects.
- Telemetry rules generate alerts for configured safety conditions.
- Users can retrieve indexed evidence through the dashboard.
- The AI analyst can call tools and answer questions using retrieved information.
- Automated tests validate core detection, alert, investigation, and tracking-evaluation logic.

## 8. Current Prototype Limitations

- Video analysis uses sampled frames rather than every frame.
- Tracking identity can change when objects disappear and reappear.
- Telemetry is simulated and is not synchronized with a real drone.
- Alert-to-video matching currently relies primarily on timestamps.
- Object detection performance depends on video quality, lighting, camera angle, and model confidence.
- The prototype does not yet provide validated real-world security performance.
