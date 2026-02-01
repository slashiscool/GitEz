"""
Note mapping utilities for converting between frequencies, MIDI notes, and note names.
"""

import math
from typing import Tuple, Optional
from config import get_config

# Note names in chromatic order
NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# Alternative names for display (flats)
NOTE_NAMES_FLAT = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]

# Guitar string standard tuning (low to high): E2, A2, D3, G3, B3, E4
GUITAR_STANDARD_TUNING = [
    ("E", 2),  # 6th string - 82.41 Hz
    ("A", 2),  # 5th string - 110.00 Hz
    ("D", 3),  # 4th string - 146.83 Hz
    ("G", 3),  # 3rd string - 196.00 Hz
    ("B", 3),  # 2nd string - 246.94 Hz
    ("E", 4),  # 1st string - 329.63 Hz
]


def frequency_to_midi(frequency: float, tuning_ref: Optional[float] = None) -> float:
    """
    Convert frequency in Hz to MIDI note number (can be fractional).

    MIDI note 69 = A4 = 440 Hz (by default)

    Args:
        frequency: Frequency in Hz
        tuning_ref: Reference frequency for A4 (default: from config)

    Returns:
        MIDI note number (float, can be fractional)
    """
    if frequency <= 0:
        return 0.0

    if tuning_ref is None:
        tuning_ref = get_config().tuning_reference

    return 69 + 12 * math.log2(frequency / tuning_ref)


def midi_to_frequency(midi_note: float, tuning_ref: Optional[float] = None) -> float:
    """
    Convert MIDI note number to frequency in Hz.

    Args:
        midi_note: MIDI note number (can be fractional)
        tuning_ref: Reference frequency for A4 (default: from config)

    Returns:
        Frequency in Hz
    """
    if tuning_ref is None:
        tuning_ref = get_config().tuning_reference

    return tuning_ref * (2 ** ((midi_note - 69) / 12))


def midi_to_note_name(midi_note: int, use_flats: bool = False) -> Tuple[str, int]:
    """
    Convert MIDI note number to note name and octave.

    Args:
        midi_note: MIDI note number (integer)
        use_flats: If True, use flat names (Db) instead of sharps (C#)

    Returns:
        Tuple of (note_name, octave)
    """
    note_index = midi_note % 12
    octave = (midi_note // 12) - 1

    names = NOTE_NAMES_FLAT if use_flats else NOTE_NAMES
    return names[note_index], octave


def note_name_to_midi(note_name: str, octave: int) -> int:
    """
    Convert note name and octave to MIDI note number.

    Args:
        note_name: Note name (e.g., "C", "C#", "Db")
        octave: Octave number

    Returns:
        MIDI note number
    """
    # Normalize note name
    note_upper = note_name.upper()

    # Handle flats by converting to sharps
    flat_to_sharp = {
        "DB": "C#", "EB": "D#", "FB": "E", "GB": "F#",
        "AB": "G#", "BB": "A#", "CB": "B"
    }
    if note_upper in flat_to_sharp:
        note_upper = flat_to_sharp[note_upper]

    try:
        note_index = NOTE_NAMES.index(note_upper)
    except ValueError:
        raise ValueError(f"Invalid note name: {note_name}")

    return (octave + 1) * 12 + note_index


def frequency_to_cents_offset(
    frequency: float,
    target_midi: Optional[int] = None,
    tuning_ref: Optional[float] = None
) -> float:
    """
    Calculate cents deviation from the nearest (or target) note.

    Args:
        frequency: Detected frequency in Hz
        target_midi: Target MIDI note (if None, uses nearest note)
        tuning_ref: Reference frequency for A4

    Returns:
        Cents offset (-50 to +50 for nearest note, can be larger for target)
    """
    if frequency <= 0:
        return 0.0

    midi_float = frequency_to_midi(frequency, tuning_ref)

    if target_midi is None:
        target_midi = round(midi_float)

    return (midi_float - target_midi) * 100


def get_nearest_note(
    frequency: float,
    tuning_ref: Optional[float] = None
) -> Tuple[int, str, int, float]:
    """
    Get the nearest note information for a frequency.

    Args:
        frequency: Frequency in Hz
        tuning_ref: Reference frequency for A4

    Returns:
        Tuple of (midi_note, note_name, octave, cents_offset)
    """
    if frequency <= 0:
        return 0, "?", 0, 0.0

    midi_float = frequency_to_midi(frequency, tuning_ref)
    midi_note = round(midi_float)
    note_name, octave = midi_to_note_name(midi_note)
    cents = (midi_float - midi_note) * 100

    return midi_note, note_name, octave, cents


def get_guitar_fret_position(
    note_name: str,
    octave: int,
    tuning: list = GUITAR_STANDARD_TUNING
) -> list:
    """
    Get possible fret positions for a note on guitar.

    Args:
        note_name: Note name
        octave: Octave number
        tuning: Guitar tuning as list of (note_name, octave) tuples

    Returns:
        List of (string_number, fret) tuples (1-indexed strings)
    """
    target_midi = note_name_to_midi(note_name, octave)
    positions = []

    for string_idx, (string_note, string_octave) in enumerate(tuning):
        string_midi = note_name_to_midi(string_note, string_octave)
        fret = target_midi - string_midi

        # Valid fret range (0-24 typical for guitar)
        if 0 <= fret <= 24:
            positions.append((6 - string_idx, fret))  # 1-indexed, low E = 6

    return positions


def is_guitar_note(frequency: float, tuning_ref: Optional[float] = None) -> bool:
    """
    Check if a frequency is within typical guitar range.

    Standard guitar range: E2 (~82 Hz) to about E6 (~1319 Hz)
    with some headroom for harmonics and extended range guitars.

    Args:
        frequency: Frequency in Hz
        tuning_ref: Reference frequency for A4

    Returns:
        True if frequency is in guitar range
    """
    config = get_config()
    return config.min_frequency <= frequency <= config.max_frequency


class NoteHistory:
    """Track recent notes for stability detection."""

    def __init__(self, window_size: int = 5):
        self.window_size = window_size
        self.midi_notes: list = []
        self.cents_offsets: list = []

    def add(self, midi_note: int, cents_offset: float):
        """Add a detected note to history."""
        self.midi_notes.append(midi_note)
        self.cents_offsets.append(cents_offset)

        # Keep window size
        if len(self.midi_notes) > self.window_size:
            self.midi_notes.pop(0)
            self.cents_offsets.pop(0)

    def is_stable(self, threshold_cents: float = 10.0) -> bool:
        """
        Check if the current note is stable.

        A note is stable if:
        1. All recent notes are the same MIDI note
        2. Cents deviation is within threshold

        Args:
            threshold_cents: Maximum cents deviation for stability

        Returns:
            True if note is stable
        """
        if len(self.midi_notes) < self.window_size:
            return False

        # All notes must be the same
        if len(set(self.midi_notes)) != 1:
            return False

        # Check cents stability (standard deviation)
        if self.cents_offsets:
            mean_cents = sum(self.cents_offsets) / len(self.cents_offsets)
            variance = sum((c - mean_cents) ** 2 for c in self.cents_offsets) / len(
                self.cents_offsets
            )
            std_dev = math.sqrt(variance)
            return std_dev <= threshold_cents

        return True

    def get_average_cents(self) -> float:
        """Get average cents offset of recent notes."""
        if not self.cents_offsets:
            return 0.0
        return sum(self.cents_offsets) / len(self.cents_offsets)

    def clear(self):
        """Clear the history."""
        self.midi_notes.clear()
        self.cents_offsets.clear()
