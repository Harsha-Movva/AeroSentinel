# AeroSentinel — AI Drone Security Analyst

AeroSentinel is a prototype AI-powered drone security monitoring system. It combines video perception, object tracking, simulated flight telemetry, persistent frame indexing, rule-based security alerts, and a tool-enabled AI analyst to support property monitoring and incident investigation.

## Features

- **Video ingestion:** Extracts timestamped frames from uploaded videos using OpenCV.
- **Object detection:** Uses YOLO11n to identify objects such as people, cars, motorcycles, and buses.
- **Object tracking:** Uses ByteTrack to associate detections across sampled frames.
- **Persistent memory:** Stores video metadata, frame indexes, and detections in SQLite.
- **Frame search:** Retrieves indexed frames using detected-object labels.
- **Telemetry simulation:** Generates sample drone location, altitude, speed, battery, and zone data.
- **Security alerts:** Applies rules for restricted-zone entry, low battery, excessive speed, and loitering.
- **Incident investigation:** Searches indexed frames around an alert's timestamp for supporting visual evidence.
- **AI analyst:** Uses a Groq-hosted language model with tools to answer questions about indexed data.
- **Interactive dashboard:** Provides Mission Control, Video Analysis, Telemetry, Security Alerts, Frame Explorer, and AI Analyst pages.

## Architecture

The system follows an Observe → Analyze → Investigate → Alert → Remember workflow.

1. OpenCV extracts frames from input videos.
2. YOLO11n detects objects and ByteTrack assigns tracking IDs.
3. Frame metadata and detections are stored in SQLite.
4. Simulated telemetry is evaluated by the security rule engine.
5. Alert investigation retrieves temporally relevant video evidence.
6. The AI analyst calls registered tools to retrieve information and answer questions.
7. Streamlit presents the results through an interactive dashboard.

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the architecture diagram and design details.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Dashboard | Streamlit |
| Video processing | OpenCV |
| Object detection | Ultralytics YOLO11n |
| Object tracking | ByteTrack |
| Database | SQLite |
| Data handling | Pandas |
| AI agent | LangChain |
| LLM provider | Groq |
| Testing | Pytest |

## Project Structure

```text
AeroSentinel/
├── app.py
├── config/
├── data/
│   ├── videos/
│   ├── frames/
│   └── telemetry/
├── docs/
│   ├── FEATURE_SPEC.md
│   ├── ARCHITECTURE.md
│   └── TESTING.md
├── src/
│   ├── agent/
│   ├── alerts/
│   ├── ingestion/
│   ├── intelligence/
│   ├── memory/
│   ├── perception/
│   └── summarization/
├── tests/
├── artifacts/
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

### 1. Clone the repository

```bash
git clone <YOUR_PRIVATE_REPOSITORY_URL>
cd AeroSentinel
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

Add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
AGENT_MODEL=openai/gpt-oss-120b
```

Keep `.env` private. Never commit API keys or credentials.

### 5. Run the dashboard

```bash
streamlit run app.py
```

Open the local URL printed in the terminal.

## Using the Prototype

1. Open the Video Analysis page and process a sample video.
2. Review detected objects and indexed frames.
3. Explore tracking IDs and detection evidence in Frame Explorer.
4. Review simulated flight telemetry and generated alerts.
5. Open an alert to inspect its investigation results.
6. Use AI Analyst to ask questions about indexed video, detections, tracking, telemetry, and alerts.

## Testing

Run the automated test suite:

```bash
python -m pytest tests/ -v
```

The current automated test suite covers alert rules, alert investigation, and tracking evaluation.

See [`docs/TESTING.md`](docs/TESTING.md) for test scenarios, experiment results, and limitations.

## Design Decisions

- **YOLO11n:** A lightweight object-detection model selected for a practical local prototype.
- **ByteTrack:** Adds object association across sequential sampled frames.
- **SQLite:** Provides a simple persistent store for frame and detection metadata without requiring a separate database server.
- **Rule-based alerts:** Make initial safety conditions explicit, testable, and easy to modify.
- **Tool-enabled AI analyst:** Allows the language model to retrieve application data through defined tools rather than relying only on conversational context.

## Current Limitations

- Telemetry is simulated and does not come from a physical drone.
- Video analysis uses sampled frames rather than processing every frame.
- Object tracking IDs are not guaranteed to represent the same real-world object throughout an entire video.
- Alert-to-video investigation currently relies on timestamp proximity; it does not establish GPS-to-image spatial correspondence.
- Security alerts are generated by configured rules, not by a fully trained anomaly-detection model.
- The prototype has not been validated for real-world deployment or safety-critical decisions.

## Future Improvements

- Integrate live drone telemetry and camera feeds.
- Add visual-language-model scene descriptions and temporal event reasoning.
- Improve tracking continuity and evaluate it against labeled ground truth.
- Correlate drone GPS and geofenced zones with visual evidence.
- Add configurable property maps, alert thresholds, and notification channels.
- Evaluate performance on larger and more diverse datasets.

## AI Assistance

AI development tools were used to assist with implementation planning, debugging, documentation, and test development. Core system behavior—including video processing, object detection and tracking, database operations, alert rules, and investigation logic—is implemented in the project code. Model and tool outputs are treated as evidence for analyst review, not as guaranteed ground truth.

## Project Status

A working prototype demonstrating local video analysis, sampled-frame indexing, object detection and tracking, simulated telemetry, rule-based alerts, evidence retrieval, and AI-assisted investigation.