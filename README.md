# NotEz - Guitar Learning Application

A desktop guitar learning application for macOS that provides real-time interactive practice with live audio feedback.

## Features

- **Real-time Pitch Detection**: Accurate note detection using the YIN algorithm
- **Live Visual Feedback**: See your played notes, cents deviation, and tuning accuracy
- **Interactive Exercises**: Practice with structured lessons for all skill levels
- **Built-in Metronome**: Practice with adjustable tempo and visual beat indicators
- **Progress Tracking**: Local storage of practice sessions and performance metrics
- **Tuner Mode**: Visual tuning assistance with cents deviation display

## Architecture

NotEz uses a hybrid architecture:

- **Frontend**: Tauri + React for a native desktop experience
- **Backend**: Python audio engine for real-time signal processing
- **Communication**: WebSocket connection for low-latency data streaming

```
┌─────────────────────────────────────────────────────────────┐
│                    Desktop UI (Tauri + React)               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ Pitch Meter  │  │  Exercises   │  │    Settings      │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
└────────────────────────────┬────────────────────────────────┘
                             │ WebSocket
┌────────────────────────────▼────────────────────────────────┐
│                Python Audio Engine                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │Audio Capture │  │Pitch Detect  │  │  Onset Detect    │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Quick Start - Easy Installation

### Option 1: One-Command Setup (Recommended)

The easiest way to get started! This automatically installs all required development tools:

```bash
# Clone the repository
git clone <repository-url>
cd GitEz

# Run the automated setup (installs Xcode CLT, Homebrew, Python, Rust, Node.js)
npm run setup
```

### Option 2: Double-Click Installer (No Terminal Required)

For users who prefer not to use the terminal:

1. Download the **Install NotEz Dev Tools.app** from the releases page
2. Double-click to run
3. Follow the on-screen instructions

Or build the installer yourself:
```bash
./installer/macos/build-installer-app.sh
# Find the app in: installer/macos/dist/
```

### Option 3: macOS Package Installer (.pkg)

For IT administrators or enterprise deployment:

```bash
# Build the .pkg installer
./installer/macos/build-pkg.sh

# Install via double-click or command line:
sudo installer -pkg installer/macos/dist/NotEz-DevTools-1.0.0.pkg -target /
```

### Check Your System

Verify all tools are installed:

```bash
npm run setup:check
# Or directly:
./scripts/install/check-system.sh
```

### Install Individual Tools

If you prefer to install tools one at a time:

```bash
npm run setup:xcode      # Xcode Command Line Tools
npm run setup:homebrew   # Homebrew Package Manager
npm run setup:python     # Python 3.11
npm run setup:rust       # Rust via rustup
npm run setup:nodejs     # Node.js 20
```

## Prerequisites

### Required Development Tools

| Tool | Version | Purpose |
|------|---------|---------|
| **Xcode CLT** | Latest | C/C++ compiler for native extensions |
| **Python** | 3.9+ | Audio processing engine |
| **Rust** | Latest | Tauri desktop framework |
| **Node.js** | 18+ | React frontend tooling |

### macOS Specific

- Xcode Command Line Tools: `xcode-select --install`

## Project Structure

```
GitEz/
├── apps/
│   └── desktop-ui/          # Tauri + React frontend
│       ├── src/             # React source code
│       │   ├── components/  # UI components
│       │   ├── pages/       # Page components
│       │   ├── store/       # Zustand state stores
│       │   └── styles/      # CSS styles
│       └── src-tauri/       # Tauri Rust backend
├── services/
│   └── audio-engine/        # Python audio processing
│       ├── audio_capture.py # Audio input handling
│       ├── pitch_detector.py# YIN pitch detection
│       ├── onset_detector.py# Note onset detection
│       ├── note_mapper.py   # Frequency to note mapping
│       ├── engine.py        # Main audio engine
│       └── server.py        # WebSocket server
└── shared/
    ├── schemas/             # Shared data schemas
    └── exercises/           # Exercise JSON files
```

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd GitEz
```

### 2. Set Up the Python Audio Engine

```bash
cd services/audio-engine

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Set Up the Frontend

```bash
cd apps/desktop-ui

# Install dependencies
npm install
```

### 4. Running the Application

You need to run both the Python audio engine and the frontend:

**Terminal 1 - Start the Audio Engine:**

```bash
cd services/audio-engine
source venv/bin/activate
python main.py

# For debug mode (mock audio, no microphone needed):
python main.py --debug
```

**Terminal 2 - Start the Frontend:**

```bash
cd apps/desktop-ui

# Development mode (web browser)
npm run dev

# Or with Tauri (native app)
npm run tauri:dev
```

### 5. Building for Production

```bash
cd apps/desktop-ui

# Build the desktop app
npm run tauri:build
```

The built application will be in `apps/desktop-ui/src-tauri/target/release/`.

## Configuration

### Audio Engine Configuration

The audio engine can be configured via environment variables or command-line arguments:

| Variable | Default | Description |
|----------|---------|-------------|
| `NOTEZ_SAMPLE_RATE` | 44100 | Audio sample rate in Hz |
| `NOTEZ_BUFFER_SIZE` | 1024 | Audio buffer size |
| `NOTEZ_TUNING_REF` | 440.0 | Reference frequency for A4 |
| `NOTEZ_NOISE_GATE` | -50.0 | Noise gate threshold in dB |
| `NOTEZ_HOST` | 127.0.0.1 | WebSocket server host |
| `NOTEZ_PORT` | 8765 | WebSocket server port |
| `NOTEZ_DEBUG` | false | Enable debug/mock mode |

### Adding New Exercises

Exercises are defined as JSON files in `shared/exercises/`. Each exercise has:

```json
{
  "id": "unique-exercise-id",
  "title": "Exercise Title",
  "description": "Description of what to practice",
  "mode": "note|scale|rhythm",
  "difficulty": "beginner|intermediate|advanced",
  "bpm": 60,
  "time_signature": [4, 4],
  "targets": [
    {
      "note_name": "C",
      "octave": 4,
      "duration_beats": 1,
      "pitch_tolerance_cents": 25,
      "timing_tolerance_ms": 100,
      "stability_required": true,
      "hint": "Optional hint text"
    }
  ],
  "scoring_rules": {
    "pitch_weight": 0.6,
    "timing_weight": 0.2,
    "stability_weight": 0.2,
    "pass_threshold": 0.7
  }
}
```

Add the exercise to `shared/exercises/index.json` to make it available in the app.

## IPC Protocol

The frontend communicates with the Python backend via WebSocket messages:

### Frontend → Backend

| Message Type | Payload | Description |
|-------------|---------|-------------|
| `start_listening` | `{device_id?: number}` | Start audio capture |
| `stop_listening` | - | Stop audio capture |
| `get_devices` | - | Request audio device list |
| `set_device` | `{device_id: number}` | Set audio input device |
| `start_metronome` | `{bpm: number}` | Start metronome |
| `stop_metronome` | - | Stop metronome |
| `set_bpm` | `{bpm: number}` | Set metronome BPM |
| `get_status` | - | Request engine status |

### Backend → Frontend

| Message Type | Payload | Description |
|-------------|---------|-------------|
| `pitch_data` | `PitchData` | Real-time pitch detection |
| `onset_detected` | `OnsetData` | Note onset detected |
| `device_list` | `{devices: Device[]}` | Available audio devices |
| `engine_status` | `EngineStatus` | Engine status update |
| `error` | `{message: string}` | Error message |

## Development

### Running Tests

```bash
# Python tests
cd services/audio-engine
pytest

# Frontend tests
cd apps/desktop-ui
npm test
```

### Code Style

- Python: Follow PEP 8
- TypeScript/React: ESLint configuration provided

## Troubleshooting

### No Audio Devices Found

- Check microphone permissions in System Preferences
- Make sure your audio interface is connected
- Try running with `--debug` to use mock audio

### High Latency

- Reduce buffer size in Settings (may increase CPU usage)
- Close other audio applications
- Use a dedicated audio interface instead of built-in microphone

### Pitch Detection Issues

- Ensure adequate signal level (check the level meter)
- Reduce background noise or increase noise gate threshold
- Play notes clearly and let them sustain

## License

MIT License - See LICENSE file for details.
