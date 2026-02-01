"""NotEz Audio Engine - Real-time guitar pitch detection."""

from .config import AudioConfig, get_config, set_config
from .engine import AudioEngine, PitchResult, OnsetResult
from .pitch_detector import YINPitchDetector, PitchDetectorWithHysteresis
from .onset_detector import OnsetDetector, BeatTracker
from .audio_capture import AudioCaptureStream, MockAudioCapture, get_audio_devices
from .note_mapper import (
    frequency_to_midi,
    midi_to_frequency,
    midi_to_note_name,
    note_name_to_midi,
    get_nearest_note,
    NoteHistory,
)

__version__ = "0.1.0"
__all__ = [
    "AudioConfig",
    "get_config",
    "set_config",
    "AudioEngine",
    "PitchResult",
    "OnsetResult",
    "YINPitchDetector",
    "PitchDetectorWithHysteresis",
    "OnsetDetector",
    "BeatTracker",
    "AudioCaptureStream",
    "MockAudioCapture",
    "get_audio_devices",
    "frequency_to_midi",
    "midi_to_frequency",
    "midi_to_note_name",
    "note_name_to_midi",
    "get_nearest_note",
    "NoteHistory",
]
