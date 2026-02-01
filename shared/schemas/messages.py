"""
IPC Message Schemas for NotEz
Defines all message types between the Python audio engine and the Tauri frontend.
"""

from dataclasses import dataclass, asdict
from enum import Enum
from typing import Optional, List
import json


class MessageType(Enum):
    """Types of messages exchanged between frontend and backend."""
    # Audio engine -> Frontend
    PITCH_DATA = "pitch_data"
    ONSET_DETECTED = "onset_detected"
    AUDIO_LEVEL = "audio_level"
    ENGINE_STATUS = "engine_status"
    DEVICE_LIST = "device_list"
    ERROR = "error"

    # Frontend -> Audio engine
    START_LISTENING = "start_listening"
    STOP_LISTENING = "stop_listening"
    SELECT_DEVICE = "select_device"
    GET_DEVICES = "get_devices"
    SET_CONFIG = "set_config"
    GET_STATUS = "get_status"


@dataclass
class PitchData:
    """Real-time pitch detection data."""
    frequency_hz: float
    midi_note: int
    note_name: str
    octave: int
    cents_offset: float
    confidence: float
    is_stable: bool
    rms_level: float
    timestamp: float

    def to_dict(self):
        return asdict(self)

    def to_json(self):
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, data: dict) -> "PitchData":
        return cls(**data)


@dataclass
class OnsetEvent:
    """Note onset detection event."""
    timestamp: float
    strength: float
    detected_note: Optional[str] = None

    def to_dict(self):
        return asdict(self)

    def to_json(self):
        return json.dumps(self.to_dict())


@dataclass
class AudioLevel:
    """Audio level data for meters."""
    rms: float
    peak: float
    is_clipping: bool
    noise_floor: float
    timestamp: float

    def to_dict(self):
        return asdict(self)


@dataclass
class EngineStatus:
    """Status of the audio engine."""
    is_running: bool
    current_device: Optional[str]
    sample_rate: int
    buffer_size: int
    latency_ms: float

    def to_dict(self):
        return asdict(self)


@dataclass
class AudioDevice:
    """Audio input device information."""
    id: int
    name: str
    channels: int
    default_sample_rate: float
    is_default: bool

    def to_dict(self):
        return asdict(self)


@dataclass
class EngineConfig:
    """Configuration for the audio engine."""
    sample_rate: int = 44100
    buffer_size: int = 1024
    noise_gate_threshold: float = -60.0  # dB
    tuning_reference: float = 440.0  # A4 Hz
    pitch_confidence_threshold: float = 0.8
    stability_threshold_cents: float = 10.0
    stability_duration_ms: float = 50.0

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "EngineConfig":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class Message:
    """Generic message wrapper for IPC."""
    type: str
    payload: dict
    timestamp: Optional[float] = None

    def to_json(self):
        return json.dumps({
            "type": self.type,
            "payload": self.payload,
            "timestamp": self.timestamp
        })

    @classmethod
    def from_json(cls, json_str: str) -> "Message":
        data = json.loads(json_str)
        return cls(
            type=data["type"],
            payload=data.get("payload", {}),
            timestamp=data.get("timestamp")
        )


# Exercise-related schemas

@dataclass
class ExerciseTarget:
    """A single target note in an exercise."""
    note_name: str
    octave: int
    duration_beats: float
    pitch_tolerance_cents: float = 25.0
    timing_tolerance_ms: float = 100.0
    stability_required: bool = True

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "ExerciseTarget":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


class ExerciseMode(Enum):
    """Types of exercises."""
    NOTE = "note"
    SCALE = "scale"
    RHYTHM = "rhythm"
    INTERVAL = "interval"
    CHORD = "chord"


class DifficultyLevel(Enum):
    """Exercise difficulty levels."""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


@dataclass
class Exercise:
    """Complete exercise definition."""
    id: str
    title: str
    description: str
    mode: str
    difficulty: str
    bpm: int
    time_signature: tuple
    targets: List[dict]
    scoring_rules: dict

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "mode": self.mode,
            "difficulty": self.difficulty,
            "bpm": self.bpm,
            "time_signature": list(self.time_signature),
            "targets": self.targets,
            "scoring_rules": self.scoring_rules
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Exercise":
        data = data.copy()
        data["time_signature"] = tuple(data.get("time_signature", [4, 4]))
        return cls(**data)


@dataclass
class ExerciseResult:
    """Result of completing an exercise."""
    exercise_id: str
    timestamp: float
    pitch_accuracy: float
    timing_accuracy: float
    overall_score: float
    notes_hit: int
    notes_total: int
    common_mistakes: List[str]
    duration_seconds: float

    def to_dict(self):
        return asdict(self)


@dataclass
class PracticeSession:
    """A practice session containing multiple exercise attempts."""
    id: str
    start_time: float
    end_time: Optional[float]
    exercises_completed: List[str]
    total_practice_time: float
    average_pitch_accuracy: float
    average_timing_accuracy: float

    def to_dict(self):
        return asdict(self)
