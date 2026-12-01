
# AeroSentinel — System Architecture

## 1. Architecture Overview

AeroSentinel follows a modular architecture that separates video ingestion, perception, telemetry monitoring, persistent memory, intelligence, and user interaction.

The system combines computer vision, rule-based security monitoring, database retrieval, and a tool-using AI analyst.

## 2. Architecture Diagram

```mermaid
flowchart TD
    A[Drone Video Input] --> B[OpenCV Video Ingestion]
    B --> C[Timestamped Frame Extraction]
    C --> D[YOLO Object Detection]
    D --> E[ByteTrack Object Tracking]
    E --> F[Frame and Detection Indexing]

    F --> G[(SQLite Database)]
    C --> H[Stored Frame Images]
    F --> I[JSON Analysis Report]

    J[Simulated Drone Telemetry] --> K[Telemetry Processing]
    K --> L[Security Rule Engine]
    L --> M[Security Alerts JSON]

    G --> N[Agent Tools]
    M --> N
    I --> N

    N --> O[LangChain AI Analyst]
    O <--> P[Groq LLM]

    O --> Q[Investigation and Evidence Retrieval]
    Q --> G

    G --> R[Streamlit Dashboard]
    H --> R
    M --> R
    O --> R
```

## 3. Major Components

### 3.1 Video Ingestion

Module: `src/ingestion/`

- Accepts MP4 video files.
- Uses OpenCV to read video metadata.
- Extracts frames at configurable time intervals.
- Assigns timestamps and frame identifiers.
- Stores extracted frame images.

### 3.2 Perception and Tracking

Module: `src/perception/`

- YOLO11n performs object detection.
- ByteTrack assigns tracking IDs across sampled frames.
- Detection records contain labels, confidence scores, bounding boxes, and tracking IDs.
- Frame annotation displays detection evidence.
- Tracking evaluator calculates tracking-ID coverage and track statistics.

### 3.3 Telemetry and Alert Processing

Modules: `src/ingestion/` and `src/alerts/`

- Generates simulated GPS, altitude, speed, battery, and zone data.
- Evaluates telemetry using configurable security rules.
- Generates alerts for restricted-zone entry, low battery, excessive speed, and loitering.
- Stores alert details, severity, evidence, and recommendations.

### 3.4 Persistent Memory

Module: `src/memory/`

SQLite stores:

- Video metadata.
- Extracted frame metadata.
- Object detection records.
- Bounding boxes and tracking IDs.

The search module supports retrieval by object class and timestamp.

### 3.5 AI Analyst

Module: `src/agent/`

- Uses LangChain for tool orchestration.
- Uses a Groq-hosted language model.
- Retrieves information through registered project tools.
- Supports video summaries, object statistics, telemetry, alert retrieval, and alert investigation.
- Uses conversational memory within an active session.

### 3.6 Investigation and Summarization

Modules: `src/intelligence/` and `src/summarization/`

- Investigates alerts against indexed video frames.
- Retrieves relevant evidence using timestamps.
- Generates structured video summaries.
- Provides context to the AI analyst.

### 3.7 User Interface

File: `app.py`

The Streamlit dashboard provides:

1. Mission Control
2. Video Analysis
3. Telemetry
4. Security Alerts
5. Frame Explorer
6. AI Analyst

## 4. Data Flow

1. A recorded video is submitted for analysis.
2. OpenCV extracts timestamped frames.
3. YOLO detects objects in each sampled frame.
4. ByteTrack assigns tracking IDs.
5. Frame metadata and detections are saved in SQLite.
6. A JSON analysis report is retained.
7. Simulated telemetry is evaluated by the security rule engine.
8. Security alerts are generated and saved.
9. Agent tools retrieve information from the database and JSON files.
10. The AI analyst uses retrieved evidence to answer operator questions.
11. Streamlit presents the results and investigation information.

## 5. Technology Stack

| Layer | Technology |
|---|---|
| Programming language | Python 3.12 |
| Video processing | OpenCV |
| Object detection | YOLO11n |
| Object tracking | ByteTrack |
| Database | SQLite |
| AI orchestration | LangChain |
| Language model provider | Groq |
| Dashboard | Streamlit |
| Data handling | Pandas |
| Testing | Pytest |

## 6. Design Decisions

- **Modular design:** Each major responsibility is separated into its own module.
- **YOLO11n:** A lightweight detection model was selected for a practical prototype.
- **ByteTrack:** Provides object identity tracking across sampled frames.
- **SQLite:** Offers a simple persistent store without requiring a separate database server.
- **Rule-based alerts:** Explicit rules make safety conditions easier to test and explain.
- **Tool-using AI analyst:** The language model retrieves project data through tools instead of relying only on its internal knowledge.
- **Configurable sampling:** Allows a trade-off between processing cost and temporal detail.

## 7. Scalability Considerations

Potential improvements include:

- Processing video streams in parallel.
- Using a message queue for telemetry and video events.
- Moving from SQLite to PostgreSQL for larger deployments.
- Adding object re-identification for longer tracking gaps.
- Using GPU inference for higher processing throughput.
- Adding real drone telemetry and geospatial zone validation.
- Introducing persistent agent memory and audit logging.

## 8. Current Architecture Limitations

The current implementation is a local prototype. Video input and telemetry are simulated or recorded rather than connected to a live drone. The AI analyst depends on retrieved project data, and alert-to-video correlation is currently time-based. Production deployment would require additional reliability, security, and real-world validation.
```

Save the file with `Ctrl + S`.

Tell me **ARCHITECTURE DONE** once saved. Then we'll move to the testing documentation and actual test evidence.