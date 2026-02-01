"""Tests for note mapping utilities."""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from note_mapper import (
    frequency_to_midi,
    midi_to_frequency,
    midi_to_note_name,
    note_name_to_midi,
    get_nearest_note,
    frequency_to_cents_offset,
    get_guitar_fret_position,
    is_guitar_note,
    NoteHistory,
    GUITAR_STANDARD_TUNING,
)


class TestFrequencyConversion:
    """Test frequency to MIDI conversion."""

    def test_a4_is_midi_69(self):
        """A4 (440 Hz) should be MIDI note 69."""
        assert abs(frequency_to_midi(440.0, 440.0) - 69) < 0.001

    def test_a3_is_midi_57(self):
        """A3 (220 Hz) should be MIDI note 57."""
        assert abs(frequency_to_midi(220.0, 440.0) - 57) < 0.001

    def test_c4_is_midi_60(self):
        """C4 (~261.63 Hz) should be MIDI note 60."""
        midi = frequency_to_midi(261.63, 440.0)
        assert abs(midi - 60) < 0.01

    def test_midi_to_frequency_roundtrip(self):
        """Converting MIDI to frequency and back should match."""
        for midi in range(36, 96):
            freq = midi_to_frequency(midi, 440.0)
            midi_back = frequency_to_midi(freq, 440.0)
            assert abs(midi_back - midi) < 0.001


class TestNoteNaming:
    """Test note naming functions."""

    def test_c4_name(self):
        """MIDI 60 should be C4."""
        note, octave = midi_to_note_name(60)
        assert note == "C" and octave == 4

    def test_all_notes_in_octave(self):
        """Test all 12 notes in an octave."""
        expected = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
        for i, expected_note in enumerate(expected):
            note, octave = midi_to_note_name(60 + i)
            assert note == expected_note
            assert octave == 4

    def test_note_name_to_midi_and_back(self):
        """Test round-trip conversion."""
        test_cases = [
            ("C", 4, 60),
            ("A", 4, 69),
            ("E", 2, 40),
            ("G", 3, 55),
            ("B", 3, 59),
        ]
        for note, octave, expected_midi in test_cases:
            midi = note_name_to_midi(note, octave)
            assert midi == expected_midi

    def test_flat_to_sharp_conversion(self):
        """Test that flat notes are converted correctly."""
        assert note_name_to_midi("Db", 4) == note_name_to_midi("C#", 4)
        assert note_name_to_midi("Eb", 4) == note_name_to_midi("D#", 4)
        assert note_name_to_midi("Bb", 4) == note_name_to_midi("A#", 4)


class TestCentsCalculation:
    """Test cents offset calculation."""

    def test_perfect_pitch(self):
        """Exact frequency should have 0 cents offset."""
        cents = frequency_to_cents_offset(440.0, 69, 440.0)
        assert abs(cents) < 0.1

    def test_sharp_pitch(self):
        """Higher frequency should be positive cents."""
        cents = frequency_to_cents_offset(445.0, 69, 440.0)
        assert cents > 0

    def test_flat_pitch(self):
        """Lower frequency should be negative cents."""
        cents = frequency_to_cents_offset(435.0, 69, 440.0)
        assert cents < 0

    def test_semitone_is_100_cents(self):
        """One semitone difference should be ~100 cents."""
        # A4 to A#4 (MIDI 69 to 70)
        a_sharp_freq = midi_to_frequency(70, 440.0)
        cents = frequency_to_cents_offset(a_sharp_freq, 69, 440.0)
        assert abs(cents - 100) < 1


class TestGuitarFretPosition:
    """Test guitar fret position calculation."""

    def test_open_strings(self):
        """Test open string positions."""
        # E2 (6th string open)
        positions = get_guitar_fret_position("E", 2)
        assert (6, 0) in positions

        # A2 (5th string open)
        positions = get_guitar_fret_position("A", 2)
        assert (5, 0) in positions

    def test_fretted_note(self):
        """Test fretted note positions."""
        # F4 can be played on 1st string, 1st fret
        positions = get_guitar_fret_position("F", 4)
        assert (1, 1) in positions

        # C4 can be played on 2nd string, 1st fret
        positions = get_guitar_fret_position("C", 4)
        assert (2, 1) in positions

    def test_multiple_positions(self):
        """Some notes can be played in multiple positions."""
        # E4 can be played on multiple strings
        positions = get_guitar_fret_position("E", 4)
        assert len(positions) >= 1


class TestGuitarRange:
    """Test guitar frequency range validation."""

    def test_valid_guitar_notes(self):
        """Test notes within guitar range."""
        assert is_guitar_note(82.41)   # E2 (low E)
        assert is_guitar_note(329.63)  # E4 (high E)
        assert is_guitar_note(440.0)   # A4

    def test_out_of_range_notes(self):
        """Test notes outside guitar range."""
        assert not is_guitar_note(30.0)   # Too low
        assert not is_guitar_note(2000.0) # Too high


class TestNoteHistory:
    """Test note stability tracking."""

    def test_empty_history(self):
        """Empty history should not be stable."""
        history = NoteHistory(window_size=5)
        assert not history.is_stable()

    def test_stable_notes(self):
        """Consistent notes should be stable."""
        history = NoteHistory(window_size=5)
        for _ in range(5):
            history.add(69, 0.0)  # Perfect A4

        assert history.is_stable(threshold_cents=10.0)

    def test_unstable_notes(self):
        """Different notes should not be stable."""
        history = NoteHistory(window_size=5)
        for i in range(5):
            history.add(60 + i, 0.0)  # Different notes

        assert not history.is_stable()

    def test_average_cents(self):
        """Test average cents calculation."""
        history = NoteHistory(window_size=3)
        history.add(69, -5.0)
        history.add(69, 0.0)
        history.add(69, 5.0)

        assert abs(history.get_average_cents() - 0.0) < 0.001

    def test_clear(self):
        """Test clearing history."""
        history = NoteHistory(window_size=5)
        for _ in range(5):
            history.add(69, 0.0)

        history.clear()
        assert not history.is_stable()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
