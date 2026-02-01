"""
Main audio engine that orchestrates pitch detection, onset detection, and IPC.
"""

import time
import numpy as np
from typing import Optional, Callable, List
from dataclasses import dataclass

from config import AudioConfig, get_config
from audio_capture import AudioCaptureStream, MockAudioCapture, get_audio_devices
from pitch_detector import (
    YINPitchDetector,
    PitchDetectorWithHysteresis,
    calculate_rms,
    calculate_db,
)
from onset_detector import OnsetDetector, BeatTracker
from note_mapper import (
    get_nearest_note,
    frequency_to_cents_offset,
    NoteHistory,
    is_guitar_note,
)


@dataclass
class PitchResult:
    """Result of pitch analysis for a single audio buffer."""
    frequency_hz: float
    midi_note: int
    note_name: str
    octave: int
    cents_offset: float
    confidence: float
    is_stable: bool
    rms_level: float
    rms_db: float
    timestamp: float
    is_valid: bool

    def to_dict(self) -> dict:
        return {
            "frequency_hz": round(self.frequency_hz, 2),
            "midi_note": self.midi_note,
            "note_name": self.note_name,
            "octave": self.octave,
            "cents_offset": round(self.cents_offset, 1),
            "confidence": round(self.confidence, 3),
            "is_stable": self.is_stable,
            "rms_level": round(self.rms_level, 6),
            "rms_db": round(self.rms_db, 1),
            "timestamp": round(self.timestamp, 4),
            "is_valid": self.is_valid,
        }


@dataclass
class OnsetResult:
    """Result of onset detection."""
    detected: bool
    strength: float
    timestamp: float
    timing_offset_ms: Optional[float] = None
    timing_quality: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "detected": self.detected,
            "strength": round(self.strength, 4),
            "timestamp": round(self.timestamp, 4),
            "timing_offset_ms": round(self.timing_offset_ms, 1) if self.timing_offset_ms else None,
            "timing_quality": self.timing_quality,
        }


class AudioEngine:
    """
    Main audio processing engine.

    Coordinates audio capture, pitch detection, onset detection,
    and sends results via callbacks.
    """

    def __init__(
        self,
        config: Optional[AudioConfig] = None,
        use_mock: bool = False,
        on_pitch: Optional[Callable[[PitchResult], None]] = None,
        on_onset: Optional[Callable[[OnsetResult], None]] = None,
        on_level: Optional[Callable[[float, float], None]] = None,
    ):
        """
        Initialize the audio engine.

        Args:
            config: Audio configuration
            use_mock: Use mock audio capture for testing
            on_pitch: Callback for pitch detection results
            on_onset: Callback for onset detection
            on_level: Callback for audio level (rms, db)
        """
        self.config = config or get_config()
        self.use_mock = use_mock

        # Callbacks
        self.on_pitch = on_pitch
        self.on_onset = on_onset
        self.on_level = on_level

        # Audio capture
        if use_mock:
            self.capture = MockAudioCapture(
                config=self.config,
                callback=self._process_audio,
            )
        else:
            self.capture = AudioCaptureStream(
                config=self.config,
                callback=self._process_audio,
            )

        # Pitch detection
        self.pitch_detector = PitchDetectorWithHysteresis(
            sample_rate=self.config.sample_rate,
            buffer_size=self.config.buffer_size,
        )

        # Note stability tracking
        self.note_history = NoteHistory(window_size=5)

        # Onset detection
        self.onset_detector = OnsetDetector(
            sample_rate=self.config.sample_rate,
            buffer_size=self.config.buffer_size,
        )

        # Beat tracking (for metronome)
        self.beat_tracker = BeatTracker(bpm=120.0)
        self.metronome_enabled = False

        # State
        self.is_running = False
        self.current_device_id: Optional[int] = None

        # Last results for polling
        self.last_pitch: Optional[PitchResult] = None
        self.last_onset: Optional[OnsetResult] = None

    def _process_audio(self, audio: np.ndarray, timestamp: float):
        """
        Process an audio buffer.

        Called by the audio capture callback.
        """
        # Calculate audio level
        rms = calculate_rms(audio)
        rms_db = calculate_db(rms)

        if self.on_level:
            self.on_level(rms, rms_db)

        # Check noise gate
        if rms_db < self.config.noise_gate_threshold_db:
            # Below noise gate - no pitch
            result = PitchResult(
                frequency_hz=0.0,
                midi_note=0,
                note_name="",
                octave=0,
                cents_offset=0.0,
                confidence=0.0,
                is_stable=False,
                rms_level=rms,
                rms_db=rms_db,
                timestamp=timestamp,
                is_valid=False,
            )
            self.last_pitch = result
            if self.on_pitch:
                self.on_pitch(result)
            return

        # Detect pitch
        frequency, confidence, note_changed = self.pitch_detector.detect(audio)

        if frequency > 0 and confidence >= self.config.pitch_confidence_threshold:
            # Valid pitch detected
            midi_note, note_name, octave, cents = get_nearest_note(
                frequency, self.config.tuning_reference
            )

            # Update note history for stability
            self.note_history.add(midi_note, cents)
            is_stable = self.note_history.is_stable(
                self.config.stability_threshold_cents
            )

            result = PitchResult(
                frequency_hz=frequency,
                midi_note=midi_note,
                note_name=note_name,
                octave=octave,
                cents_offset=cents,
                confidence=confidence,
                is_stable=is_stable,
                rms_level=rms,
                rms_db=rms_db,
                timestamp=timestamp,
                is_valid=True,
            )
        else:
            # No valid pitch
            result = PitchResult(
                frequency_hz=0.0,
                midi_note=0,
                note_name="",
                octave=0,
                cents_offset=0.0,
                confidence=confidence,
                is_stable=False,
                rms_level=rms,
                rms_db=rms_db,
                timestamp=timestamp,
                is_valid=False,
            )
            self.note_history.clear()

        self.last_pitch = result
        if self.on_pitch:
            self.on_pitch(result)

        # Detect onset
        onset_detected, onset_strength = self.onset_detector.detect(audio)

        if onset_detected:
            # Calculate timing offset if metronome is running
            timing_offset = None
            timing_quality = None

            if self.metronome_enabled:
                timing_offset, timing_quality = self.beat_tracker.get_timing_offset(
                    timestamp
                )

            onset_result = OnsetResult(
                detected=True,
                strength=onset_strength,
                timestamp=timestamp,
                timing_offset_ms=timing_offset,
                timing_quality=timing_quality,
            )
            self.last_onset = onset_result

            if self.on_onset:
                self.on_onset(onset_result)

    def start(self, device_id: Optional[int] = None):
        """
        Start the audio engine.

        Args:
            device_id: Audio device ID to use
        """
        if self.is_running:
            return

        self.current_device_id = device_id
        self.capture.start(device_id)
        self.is_running = True

        # Start beat tracker if metronome enabled
        if self.metronome_enabled:
            self.beat_tracker.start(time.time())

    def stop(self):
        """Stop the audio engine."""
        if not self.is_running:
            return

        self.capture.stop()
        self.is_running = False
        self.beat_tracker.stop()

    def set_device(self, device_id: int):
        """
        Change audio device.

        Args:
            device_id: New device ID
        """
        was_running = self.is_running

        if was_running:
            self.stop()

        self.current_device_id = device_id

        if was_running:
            self.start(device_id)

    def set_mock_frequency(self, frequency: float):
        """Set test frequency for mock mode."""
        if self.use_mock and hasattr(self.capture, "set_test_frequency"):
            self.capture.set_test_frequency(frequency)

    def start_metronome(self, bpm: float = 120.0):
        """Start the metronome."""
        self.beat_tracker.set_bpm(bpm)
        self.metronome_enabled = True
        if self.is_running:
            self.beat_tracker.start(time.time())

    def stop_metronome(self):
        """Stop the metronome."""
        self.metronome_enabled = False
        self.beat_tracker.stop()

    def set_bpm(self, bpm: float):
        """Set metronome BPM."""
        self.beat_tracker.set_bpm(bpm)

    def get_current_beat(self) -> tuple:
        """Get current beat information."""
        if not self.metronome_enabled:
            return 0, 0.0
        return self.beat_tracker.get_current_beat(time.time())

    def get_status(self) -> dict:
        """Get engine status."""
        return {
            "is_running": self.is_running,
            "current_device_id": self.current_device_id,
            "sample_rate": self.config.sample_rate,
            "buffer_size": self.config.buffer_size,
            "latency_ms": self.capture.get_latency() if self.is_running else 0,
            "metronome_enabled": self.metronome_enabled,
            "metronome_bpm": self.beat_tracker.bpm,
            "mock_mode": self.use_mock,
            "capture_stats": self.capture.get_stats(),
        }

    def get_devices(self) -> List[dict]:
        """Get available audio devices."""
        return [d.to_dict() for d in get_audio_devices()]

    def update_config(self, **kwargs):
        """
        Update configuration.

        Restarts the engine if necessary.
        """
        was_running = self.is_running
        needs_restart = False

        # Check if restart is needed
        restart_keys = {"sample_rate", "buffer_size", "device_id"}
        if any(k in kwargs for k in restart_keys):
            needs_restart = True

        if needs_restart and was_running:
            self.stop()

        # Update config
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)

        # Reinitialize detectors if sample rate changed
        if "sample_rate" in kwargs or "buffer_size" in kwargs:
            self.pitch_detector = PitchDetectorWithHysteresis(
                sample_rate=self.config.sample_rate,
                buffer_size=self.config.buffer_size,
            )
            self.onset_detector = OnsetDetector(
                sample_rate=self.config.sample_rate,
                buffer_size=self.config.buffer_size,
            )

        if needs_restart and was_running:
            self.start(self.current_device_id)
