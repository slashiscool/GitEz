"""Tests for pitch detection."""

import numpy as np
import pytest
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pitch_detector import YINPitchDetector, calculate_rms, calculate_db
from note_mapper import (
    frequency_to_midi,
    midi_to_frequency,
    midi_to_note_name,
    note_name_to_midi,
    get_nearest_note,
)


class TestNoteMapper:
    """Tests for note mapping utilities."""

    def test_frequency_to_midi_a4(self):
        """A4 = 440 Hz should be MIDI note 69."""
        midi = frequency_to_midi(440.0, tuning_ref=440.0)
        assert abs(midi - 69) < 0.001

    def test_midi_to_frequency_a4(self):
        """MIDI note 69 should be 440 Hz."""
        freq = midi_to_frequency(69, tuning_ref=440.0)
        assert abs(freq - 440.0) < 0.001

    def test_midi_to_note_name(self):
        """Test MIDI to note name conversion."""
        note, octave = midi_to_note_name(60)
        assert note == "C" and octave == 4

        note, octave = midi_to_note_name(69)
        assert note == "A" and octave == 4

        note, octave = midi_to_note_name(40)
        assert note == "E" and octave == 2  # Low E on guitar

    def test_note_name_to_midi(self):
        """Test note name to MIDI conversion."""
        assert note_name_to_midi("C", 4) == 60
        assert note_name_to_midi("A", 4) == 69
        assert note_name_to_midi("E", 2) == 40

    def test_get_nearest_note(self):
        """Test getting nearest note from frequency."""
        # Test A4
        midi, note, octave, cents = get_nearest_note(440.0, tuning_ref=440.0)
        assert midi == 69
        assert note == "A"
        assert octave == 4
        assert abs(cents) < 1

        # Test slightly sharp A4
        midi, note, octave, cents = get_nearest_note(445.0, tuning_ref=440.0)
        assert midi == 69
        assert note == "A"
        assert cents > 0  # Sharp

        # Test slightly flat A4
        midi, note, octave, cents = get_nearest_note(435.0, tuning_ref=440.0)
        assert midi == 69
        assert note == "A"
        assert cents < 0  # Flat


class TestYINPitchDetector:
    """Tests for YIN pitch detection algorithm."""

    @pytest.fixture
    def detector(self):
        """Create a pitch detector for testing."""
        return YINPitchDetector(
            sample_rate=44100,
            buffer_size=2048,
            threshold=0.1,
            min_frequency=60.0,
            max_frequency=1400.0,
        )

    def generate_sine(self, frequency: float, duration: float, sample_rate: int = 44100) -> np.ndarray:
        """Generate a sine wave test signal."""
        t = np.arange(int(duration * sample_rate)) / sample_rate
        return np.sin(2 * np.pi * frequency * t).astype(np.float32)

    def test_detect_a4(self, detector):
        """Test detection of A4 (440 Hz)."""
        audio = self.generate_sine(440.0, 0.1)
        freq, confidence = detector.detect(audio)

        assert abs(freq - 440.0) < 5.0  # Within 5 Hz
        assert confidence > 0.8

    def test_detect_e2(self, detector):
        """Test detection of low E (82.41 Hz) - guitar low string."""
        audio = self.generate_sine(82.41, 0.1)
        freq, confidence = detector.detect(audio)

        assert abs(freq - 82.41) < 3.0
        assert confidence > 0.7

    def test_detect_e4(self, detector):
        """Test detection of high E (329.63 Hz) - guitar high string."""
        audio = self.generate_sine(329.63, 0.1)
        freq, confidence = detector.detect(audio)

        assert abs(freq - 329.63) < 5.0
        assert confidence > 0.8

    def test_silence(self, detector):
        """Test with silence - should return no pitch."""
        audio = np.zeros(2048, dtype=np.float32)
        freq, confidence = detector.detect(audio)

        # Should return 0 or very low confidence for silence
        assert freq == 0.0 or confidence < 0.5

    def test_noise(self, detector):
        """Test with random noise - should return no stable pitch."""
        audio = np.random.randn(2048).astype(np.float32) * 0.1
        freq, confidence = detector.detect(audio)

        # Noise should have low confidence
        assert confidence < 0.7


class TestAudioUtilities:
    """Tests for audio utility functions."""

    def test_calculate_rms(self):
        """Test RMS calculation."""
        # Sine wave with amplitude 1 should have RMS of ~0.707
        t = np.arange(44100) / 44100
        audio = np.sin(2 * np.pi * 440 * t)
        rms = calculate_rms(audio)

        assert abs(rms - 0.707) < 0.01

    def test_calculate_db(self):
        """Test dB calculation."""
        # RMS of 1.0 should be 0 dB
        assert abs(calculate_db(1.0) - 0.0) < 0.001

        # RMS of 0.1 should be -20 dB
        assert abs(calculate_db(0.1) - (-20.0)) < 0.001

        # Zero should return very low dB
        assert calculate_db(0.0) <= -90


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
