"""
Pitch detection using the YIN algorithm.

The YIN algorithm is a fundamental frequency estimation algorithm
that is robust and accurate for monophonic signals like guitar.
"""

import numpy as np
from typing import Tuple, Optional
from config import get_config


class YINPitchDetector:
    """
    YIN algorithm implementation for pitch detection.

    Reference: "YIN, a fundamental frequency estimator for speech and music"
    by Alain de Cheveigné and Hideki Kawahara (2002)
    """

    def __init__(
        self,
        sample_rate: int = 44100,
        buffer_size: int = 1024,
        threshold: float = 0.1,
        min_frequency: float = 60.0,
        max_frequency: float = 1400.0,
    ):
        """
        Initialize the YIN pitch detector.

        Args:
            sample_rate: Audio sample rate in Hz
            buffer_size: Size of audio buffer
            threshold: YIN threshold for pitch detection (lower = stricter)
            min_frequency: Minimum detectable frequency
            max_frequency: Maximum detectable frequency
        """
        self.sample_rate = sample_rate
        self.buffer_size = buffer_size
        self.threshold = threshold
        self.min_frequency = min_frequency
        self.max_frequency = max_frequency

        # Calculate tau range based on frequency limits
        self.tau_min = int(sample_rate / max_frequency)
        self.tau_max = min(int(sample_rate / min_frequency), buffer_size // 2)

        # Pre-allocate arrays for efficiency
        self._difference = np.zeros(self.tau_max)
        self._cumulative_mean = np.zeros(self.tau_max)

    def _difference_function(self, audio: np.ndarray) -> np.ndarray:
        """
        Compute the difference function d(tau).

        d(tau) = sum((x[j] - x[j + tau])^2) for j in range(W)

        This is the core of YIN - it measures how different the signal
        is from a delayed version of itself.
        """
        n = len(audio)
        tau_max = min(self.tau_max, n // 2)

        # Using autocorrelation for efficient computation
        # d(tau) = r(0) + r_shifted(0) - 2*r(tau)
        # where r(tau) is the autocorrelation at lag tau

        # Compute using FFT for efficiency
        fft_size = 1
        while fft_size < 2 * n:
            fft_size *= 2

        # Zero-pad and compute FFT
        audio_padded = np.zeros(fft_size)
        audio_padded[:n] = audio

        fft_audio = np.fft.rfft(audio_padded)
        acf = np.fft.irfft(fft_audio * np.conj(fft_audio))

        # Compute difference function
        diff = np.zeros(tau_max)
        diff[0] = 0

        # r(0) for the signal
        audio_sq_sum = np.sum(audio[:n - tau_max] ** 2)

        for tau in range(1, tau_max):
            # Energy of delayed signal
            shifted_sq_sum = np.sum(audio[tau:n - tau_max + tau] ** 2)
            # Difference function
            diff[tau] = audio_sq_sum + shifted_sq_sum - 2 * acf[tau]

        return diff

    def _cumulative_mean_normalized_difference(
        self, difference: np.ndarray
    ) -> np.ndarray:
        """
        Compute the cumulative mean normalized difference function d'(tau).

        d'(tau) = d(tau) / ((1/tau) * sum(d(j) for j in range(1, tau+1)))

        This normalizes the difference function to make the threshold
        frequency-independent.
        """
        cmnd = np.zeros_like(difference)
        cmnd[0] = 1.0

        running_sum = 0.0
        for tau in range(1, len(difference)):
            running_sum += difference[tau]
            if running_sum == 0:
                cmnd[tau] = 1.0
            else:
                cmnd[tau] = difference[tau] * tau / running_sum

        return cmnd

    def _absolute_threshold(self, cmnd: np.ndarray) -> int:
        """
        Find the first tau where cmnd is below threshold.

        This implements step 4 of YIN - finding the first dip below
        the threshold, with a preference for the first local minimum.
        """
        tau = self.tau_min

        while tau < len(cmnd):
            if cmnd[tau] < self.threshold:
                # Found a value below threshold, look for local minimum
                while tau + 1 < len(cmnd) and cmnd[tau + 1] < cmnd[tau]:
                    tau += 1
                return tau
            tau += 1

        # No pitch found below threshold, return the global minimum
        return int(np.argmin(cmnd[self.tau_min:])) + self.tau_min

    def _parabolic_interpolation(
        self, cmnd: np.ndarray, tau: int
    ) -> Tuple[float, float]:
        """
        Refine tau estimate using parabolic interpolation.

        Fits a parabola to the three points around the minimum
        to get sub-sample accuracy.

        Returns:
            Tuple of (refined_tau, confidence)
        """
        if tau <= 0 or tau >= len(cmnd) - 1:
            return float(tau), 1.0 - cmnd[tau]

        # Three-point parabolic interpolation
        s0 = cmnd[tau - 1]
        s1 = cmnd[tau]
        s2 = cmnd[tau + 1]

        # Avoid division by zero
        denominator = 2 * (2 * s1 - s2 - s0)
        if abs(denominator) < 1e-10:
            return float(tau), 1.0 - s1

        # Parabolic peak location
        tau_refined = tau + (s0 - s2) / denominator

        # Confidence is 1 - cmnd value (higher cmnd = lower confidence)
        confidence = 1.0 - s1

        return tau_refined, confidence

    def detect(self, audio: np.ndarray) -> Tuple[float, float]:
        """
        Detect the fundamental frequency in an audio buffer.

        Args:
            audio: Audio samples as numpy array (mono, float32)

        Returns:
            Tuple of (frequency_hz, confidence)
            Returns (0.0, 0.0) if no pitch detected
        """
        if len(audio) < self.tau_max * 2:
            return 0.0, 0.0

        # Normalize audio
        audio = audio.astype(np.float64)
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            audio = audio / max_val

        # Step 1-2: Compute difference function
        difference = self._difference_function(audio)

        # Step 3: Cumulative mean normalized difference
        cmnd = self._cumulative_mean_normalized_difference(difference)

        # Step 4: Absolute threshold
        tau = self._absolute_threshold(cmnd)

        # Check if we found a valid pitch
        if tau <= self.tau_min or tau >= len(cmnd) - 1:
            return 0.0, 0.0

        # Step 5: Parabolic interpolation
        tau_refined, confidence = self._parabolic_interpolation(cmnd, tau)

        # Convert tau to frequency
        if tau_refined > 0:
            frequency = self.sample_rate / tau_refined
        else:
            return 0.0, 0.0

        # Validate frequency range
        if not (self.min_frequency <= frequency <= self.max_frequency):
            return 0.0, 0.0

        return frequency, confidence


class PitchDetectorWithHysteresis:
    """
    Pitch detector with hysteresis to avoid flickering between notes.
    """

    def __init__(
        self,
        sample_rate: int = 44100,
        buffer_size: int = 1024,
        hysteresis_cents: float = 25.0,
    ):
        """
        Initialize the pitch detector with hysteresis.

        Args:
            sample_rate: Audio sample rate
            buffer_size: Buffer size
            hysteresis_cents: Cents threshold before switching notes
        """
        config = get_config()

        self.detector = YINPitchDetector(
            sample_rate=sample_rate,
            buffer_size=buffer_size,
            threshold=0.1,
            min_frequency=config.min_frequency,
            max_frequency=config.max_frequency,
        )

        self.hysteresis_cents = hysteresis_cents
        self.last_midi_note: Optional[int] = None
        self.confidence_threshold = config.pitch_confidence_threshold

    def detect(self, audio: np.ndarray) -> Tuple[float, float, bool]:
        """
        Detect pitch with hysteresis.

        Args:
            audio: Audio buffer

        Returns:
            Tuple of (frequency, confidence, note_changed)
        """
        frequency, confidence = self.detector.detect(audio)

        if frequency <= 0 or confidence < self.confidence_threshold:
            return 0.0, 0.0, False

        # Convert to MIDI for comparison
        from note_mapper import frequency_to_midi

        midi_float = frequency_to_midi(frequency)
        midi_note = round(midi_float)
        cents_from_note = (midi_float - midi_note) * 100

        note_changed = False

        if self.last_midi_note is None:
            # First detection
            self.last_midi_note = midi_note
            note_changed = True
        elif midi_note != self.last_midi_note:
            # Check if we should switch notes (hysteresis)
            cents_from_last = (midi_float - self.last_midi_note) * 100

            if abs(cents_from_last) > self.hysteresis_cents:
                self.last_midi_note = midi_note
                note_changed = True

        return frequency, confidence, note_changed

    def reset(self):
        """Reset the hysteresis state."""
        self.last_midi_note = None


def calculate_rms(audio: np.ndarray) -> float:
    """Calculate RMS (Root Mean Square) level of audio."""
    return float(np.sqrt(np.mean(audio ** 2)))


def calculate_db(rms: float, reference: float = 1.0) -> float:
    """Convert RMS to decibels."""
    if rms <= 0:
        return -100.0
    return 20 * np.log10(rms / reference)
