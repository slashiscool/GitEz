"""
Onset detection for detecting when notes start.

Uses spectral flux and energy-based methods to detect note attacks.
"""

import numpy as np
from typing import Optional, Tuple
from collections import deque


class OnsetDetector:
    """
    Detect note onsets using spectral flux and energy methods.
    """

    def __init__(
        self,
        sample_rate: int = 44100,
        buffer_size: int = 1024,
        threshold: float = 0.1,
        min_interval_ms: float = 50.0,
    ):
        """
        Initialize the onset detector.

        Args:
            sample_rate: Audio sample rate
            buffer_size: Size of audio buffers
            threshold: Detection threshold (0-1)
            min_interval_ms: Minimum time between onsets
        """
        self.sample_rate = sample_rate
        self.buffer_size = buffer_size
        self.threshold = threshold
        self.min_interval_samples = int(min_interval_ms * sample_rate / 1000)

        # Previous frame data for spectral flux
        self.prev_spectrum: Optional[np.ndarray] = None
        self.prev_energy: float = 0.0

        # Adaptive threshold
        self.flux_history = deque(maxlen=20)
        self.energy_history = deque(maxlen=20)

        # Timing
        self.samples_since_onset = self.min_interval_samples
        self.last_onset_time: Optional[float] = None

        # Running time counter
        self.total_samples: int = 0

    def _compute_spectrum(self, audio: np.ndarray) -> np.ndarray:
        """Compute magnitude spectrum of audio buffer."""
        # Apply Hann window
        window = np.hanning(len(audio))
        windowed = audio * window

        # Compute FFT
        spectrum = np.abs(np.fft.rfft(windowed))

        return spectrum

    def _spectral_flux(self, spectrum: np.ndarray) -> float:
        """
        Compute spectral flux (positive differences only).

        Spectral flux measures the change in spectral content,
        which is high at note onsets.
        """
        if self.prev_spectrum is None or len(spectrum) != len(self.prev_spectrum):
            self.prev_spectrum = spectrum
            return 0.0

        # Only count positive changes (increases in energy)
        diff = spectrum - self.prev_spectrum
        flux = np.sum(np.maximum(diff, 0))

        self.prev_spectrum = spectrum.copy()

        return flux

    def _energy_change(self, audio: np.ndarray) -> float:
        """
        Compute energy change between frames.

        Large positive energy changes indicate note onsets.
        """
        energy = np.sum(audio ** 2) / len(audio)
        change = energy - self.prev_energy
        self.prev_energy = energy

        return max(change, 0)  # Only positive changes

    def _adaptive_threshold(self, value: float, history: deque) -> bool:
        """
        Check if value exceeds adaptive threshold.

        The threshold adapts based on recent history.
        """
        if len(history) < 5:
            history.append(value)
            return value > self.threshold

        # Threshold is mean + std_dev * multiplier
        mean_val = np.mean(history)
        std_val = np.std(history) if len(history) > 1 else 0

        adaptive_thresh = mean_val + 2.0 * std_val + self.threshold

        history.append(value)

        return value > adaptive_thresh

    def detect(self, audio: np.ndarray) -> Tuple[bool, float]:
        """
        Detect onset in audio buffer.

        Args:
            audio: Audio buffer (numpy array)

        Returns:
            Tuple of (onset_detected, strength)
        """
        self.samples_since_onset += len(audio)
        self.total_samples += len(audio)

        # Compute detection metrics
        spectrum = self._compute_spectrum(audio)
        flux = self._spectral_flux(spectrum)
        energy_change = self._energy_change(audio)

        # Combine metrics
        combined = flux * 0.7 + energy_change * 1000 * 0.3

        # Check if above threshold
        is_onset = self._adaptive_threshold(combined, self.flux_history)

        # Enforce minimum interval
        if is_onset and self.samples_since_onset < self.min_interval_samples:
            is_onset = False

        if is_onset:
            strength = combined
            self.samples_since_onset = 0
            self.last_onset_time = self.total_samples / self.sample_rate
            return True, strength

        return False, 0.0

    def get_current_time(self) -> float:
        """Get current time in seconds since start."""
        return self.total_samples / self.sample_rate

    def reset(self):
        """Reset the detector state."""
        self.prev_spectrum = None
        self.prev_energy = 0.0
        self.flux_history.clear()
        self.energy_history.clear()
        self.samples_since_onset = self.min_interval_samples
        self.last_onset_time = None
        self.total_samples = 0


class BeatTracker:
    """
    Simple beat tracker for aligning onsets to a metronome grid.
    """

    def __init__(self, bpm: float = 120.0, beats_per_measure: int = 4):
        """
        Initialize beat tracker.

        Args:
            bpm: Beats per minute
            beats_per_measure: Beats per measure (time signature numerator)
        """
        self.bpm = bpm
        self.beats_per_measure = beats_per_measure
        self.beat_duration = 60.0 / bpm  # seconds per beat
        self.start_time: Optional[float] = None

    def start(self, time: float = 0.0):
        """Start the beat tracker at given time."""
        self.start_time = time

    def stop(self):
        """Stop the beat tracker."""
        self.start_time = None

    def set_bpm(self, bpm: float):
        """Update BPM."""
        self.bpm = bpm
        self.beat_duration = 60.0 / bpm

    def get_current_beat(self, time: float) -> Tuple[int, float]:
        """
        Get current beat number and position within beat.

        Args:
            time: Current time in seconds

        Returns:
            Tuple of (beat_number, beat_fraction)
            beat_fraction is 0.0 at beat start, 1.0 at next beat
        """
        if self.start_time is None:
            return 0, 0.0

        elapsed = time - self.start_time
        if elapsed < 0:
            return 0, 0.0

        beats_elapsed = elapsed / self.beat_duration
        beat_number = int(beats_elapsed)
        beat_fraction = beats_elapsed - beat_number

        return beat_number, beat_fraction

    def get_timing_offset(self, onset_time: float) -> Tuple[float, str]:
        """
        Calculate timing offset from nearest beat.

        Args:
            onset_time: Time of detected onset

        Returns:
            Tuple of (offset_ms, timing_quality)
            offset_ms: Milliseconds from nearest beat (negative = early)
            timing_quality: "early", "late", or "on_time"
        """
        if self.start_time is None:
            return 0.0, "unknown"

        beat_number, beat_fraction = self.get_current_beat(onset_time)

        # Distance to nearest beat
        if beat_fraction <= 0.5:
            # Closer to current beat (late or on time)
            offset_beats = beat_fraction
        else:
            # Closer to next beat (early)
            offset_beats = beat_fraction - 1.0

        offset_ms = offset_beats * self.beat_duration * 1000

        # Classify timing
        if abs(offset_ms) <= 25:
            quality = "on_time"
        elif offset_ms < 0:
            quality = "early"
        else:
            quality = "late"

        return offset_ms, quality

    def get_beat_times(self, start_time: float, end_time: float) -> list:
        """
        Get list of beat times in a time range.

        Useful for visualization.
        """
        if self.start_time is None:
            return []

        times = []
        beat_num, _ = self.get_current_beat(start_time)

        while True:
            beat_time = self.start_time + beat_num * self.beat_duration
            if beat_time > end_time:
                break
            if beat_time >= start_time:
                times.append(beat_time)
            beat_num += 1

        return times
