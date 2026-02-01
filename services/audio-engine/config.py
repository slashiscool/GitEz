"""
Configuration management for the audio engine.
"""

import os
from dataclasses import dataclass, field
from typing import Optional
import json


@dataclass
class AudioConfig:
    """Audio engine configuration."""
    # Audio input settings
    sample_rate: int = 44100
    buffer_size: int = 1024
    channels: int = 1
    device_id: Optional[int] = None

    # Pitch detection settings
    tuning_reference: float = 440.0  # A4 in Hz
    pitch_confidence_threshold: float = 0.8
    min_frequency: float = 60.0  # ~B1 (lowest guitar note in standard tuning)
    max_frequency: float = 1400.0  # ~F6 (high on guitar neck)

    # Note stability settings
    stability_threshold_cents: float = 10.0
    stability_duration_ms: float = 50.0
    stability_samples: int = field(init=False)

    # Noise gate settings
    noise_gate_threshold_db: float = -50.0
    noise_floor_db: float = -60.0

    # Server settings
    host: str = "127.0.0.1"
    port: int = 8765

    # Debug settings
    debug_mode: bool = False
    log_pitch_data: bool = False

    def __post_init__(self):
        """Calculate derived values."""
        # Number of consecutive stable samples needed
        samples_per_second = self.sample_rate / self.buffer_size
        self.stability_samples = int(
            (self.stability_duration_ms / 1000.0) * samples_per_second
        )

    @classmethod
    def from_env(cls) -> "AudioConfig":
        """Create config from environment variables."""
        return cls(
            sample_rate=int(os.getenv("NOTEZ_SAMPLE_RATE", "44100")),
            buffer_size=int(os.getenv("NOTEZ_BUFFER_SIZE", "1024")),
            tuning_reference=float(os.getenv("NOTEZ_TUNING_REF", "440.0")),
            noise_gate_threshold_db=float(os.getenv("NOTEZ_NOISE_GATE", "-50.0")),
            host=os.getenv("NOTEZ_HOST", "127.0.0.1"),
            port=int(os.getenv("NOTEZ_PORT", "8765")),
            debug_mode=os.getenv("NOTEZ_DEBUG", "false").lower() == "true",
        )

    @classmethod
    def from_file(cls, path: str) -> "AudioConfig":
        """Load config from JSON file."""
        with open(path, "r") as f:
            data = json.load(f)
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "sample_rate": self.sample_rate,
            "buffer_size": self.buffer_size,
            "channels": self.channels,
            "device_id": self.device_id,
            "tuning_reference": self.tuning_reference,
            "pitch_confidence_threshold": self.pitch_confidence_threshold,
            "min_frequency": self.min_frequency,
            "max_frequency": self.max_frequency,
            "stability_threshold_cents": self.stability_threshold_cents,
            "stability_duration_ms": self.stability_duration_ms,
            "noise_gate_threshold_db": self.noise_gate_threshold_db,
            "host": self.host,
            "port": self.port,
            "debug_mode": self.debug_mode,
        }

    def save(self, path: str):
        """Save config to JSON file."""
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)


# Global config instance
_config: Optional[AudioConfig] = None


def get_config() -> AudioConfig:
    """Get the global config instance."""
    global _config
    if _config is None:
        _config = AudioConfig.from_env()
    return _config


def set_config(config: AudioConfig):
    """Set the global config instance."""
    global _config
    _config = config
