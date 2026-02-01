"""
Audio capture module for real-time audio input.

Handles audio device selection, configuration, and streaming.
"""

import sounddevice as sd
import numpy as np
from typing import Callable, Optional, List
from dataclasses import dataclass
import threading
import queue
import time

from config import AudioConfig, get_config


@dataclass
class AudioDeviceInfo:
    """Information about an audio input device."""
    id: int
    name: str
    channels: int
    default_sample_rate: float
    is_default: bool

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "channels": self.channels,
            "default_sample_rate": self.default_sample_rate,
            "is_default": self.is_default,
        }


def get_audio_devices() -> List[AudioDeviceInfo]:
    """
    Get list of available audio input devices.

    Returns:
        List of AudioDeviceInfo objects
    """
    devices = []
    default_device = sd.default.device[0]  # Input device

    for i, device in enumerate(sd.query_devices()):
        if device["max_input_channels"] > 0:
            devices.append(AudioDeviceInfo(
                id=i,
                name=device["name"],
                channels=device["max_input_channels"],
                default_sample_rate=device["default_samplerate"],
                is_default=(i == default_device),
            ))

    return devices


def get_default_device() -> Optional[AudioDeviceInfo]:
    """Get the default audio input device."""
    devices = get_audio_devices()
    for device in devices:
        if device.is_default:
            return device
    return devices[0] if devices else None


class AudioCaptureStream:
    """
    Real-time audio capture stream.

    Uses sounddevice for low-latency audio input with callbacks.
    """

    def __init__(
        self,
        config: Optional[AudioConfig] = None,
        callback: Optional[Callable[[np.ndarray, float], None]] = None,
    ):
        """
        Initialize the audio capture stream.

        Args:
            config: Audio configuration (uses global config if None)
            callback: Function called with (audio_buffer, timestamp) for each buffer
        """
        self.config = config or get_config()
        self.callback = callback

        self.stream: Optional[sd.InputStream] = None
        self.is_running = False
        self.start_time: Optional[float] = None

        # Buffer queue for non-callback access
        self.buffer_queue: queue.Queue = queue.Queue(maxsize=100)

        # Statistics
        self.total_frames = 0
        self.dropped_frames = 0

    def _audio_callback(
        self,
        indata: np.ndarray,
        frames: int,
        time_info,
        status: sd.CallbackFlags,
    ):
        """Internal callback for sounddevice stream."""
        if status:
            if status.input_overflow:
                self.dropped_frames += 1

        # Get timestamp
        if self.start_time is None:
            self.start_time = time.time()
        timestamp = time.time() - self.start_time

        # Convert to mono if needed
        if indata.shape[1] > 1:
            audio = np.mean(indata, axis=1)
        else:
            audio = indata[:, 0]

        # Convert to float32
        audio = audio.astype(np.float32)

        self.total_frames += frames

        # Call user callback
        if self.callback:
            self.callback(audio, timestamp)

        # Also put in queue for polling access
        try:
            self.buffer_queue.put_nowait((audio.copy(), timestamp))
        except queue.Full:
            self.dropped_frames += 1

    def start(self, device_id: Optional[int] = None):
        """
        Start capturing audio.

        Args:
            device_id: Audio device ID (uses config or default if None)
        """
        if self.is_running:
            return

        device = device_id if device_id is not None else self.config.device_id

        self.stream = sd.InputStream(
            device=device,
            channels=self.config.channels,
            samplerate=self.config.sample_rate,
            blocksize=self.config.buffer_size,
            dtype=np.float32,
            callback=self._audio_callback,
        )

        self.start_time = None
        self.total_frames = 0
        self.dropped_frames = 0

        # Clear queue
        while not self.buffer_queue.empty():
            try:
                self.buffer_queue.get_nowait()
            except queue.Empty:
                break

        self.stream.start()
        self.is_running = True

    def stop(self):
        """Stop capturing audio."""
        if not self.is_running:
            return

        self.is_running = False

        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None

    def get_buffer(self, timeout: float = 0.1) -> Optional[tuple]:
        """
        Get the next audio buffer from the queue.

        Args:
            timeout: Maximum time to wait for buffer

        Returns:
            Tuple of (audio_buffer, timestamp) or None if timeout
        """
        try:
            return self.buffer_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def get_latency(self) -> float:
        """Get estimated input latency in milliseconds."""
        if self.stream:
            return self.stream.latency[0] * 1000  # Convert to ms
        return 0.0

    def get_stats(self) -> dict:
        """Get capture statistics."""
        return {
            "total_frames": self.total_frames,
            "dropped_frames": self.dropped_frames,
            "is_running": self.is_running,
            "latency_ms": self.get_latency(),
        }


class MockAudioCapture:
    """
    Mock audio capture for testing without a real audio device.

    Generates test signals (sine waves, silence, noise) for development.
    """

    def __init__(
        self,
        config: Optional[AudioConfig] = None,
        callback: Optional[Callable[[np.ndarray, float], None]] = None,
    ):
        """Initialize mock audio capture."""
        self.config = config or get_config()
        self.callback = callback

        self.is_running = False
        self.start_time: Optional[float] = None

        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()

        # Test signal configuration
        self.test_frequency = 440.0  # A4
        self.test_amplitude = 0.5
        self.add_noise = True
        self.noise_level = 0.01

        # Phase tracking for continuous sine wave
        self._phase = 0.0

    def set_test_frequency(self, frequency: float):
        """Set the test signal frequency."""
        self.test_frequency = frequency

    def _generate_buffer(self) -> np.ndarray:
        """Generate a test audio buffer."""
        t = np.arange(self.config.buffer_size) / self.config.sample_rate

        # Generate sine wave with continuous phase
        buffer = self.test_amplitude * np.sin(
            2 * np.pi * self.test_frequency * t + self._phase
        )

        # Update phase for next buffer
        self._phase += 2 * np.pi * self.test_frequency * self.config.buffer_size / self.config.sample_rate
        self._phase %= 2 * np.pi

        # Add noise
        if self.add_noise:
            buffer += np.random.randn(self.config.buffer_size) * self.noise_level

        return buffer.astype(np.float32)

    def _capture_thread(self):
        """Thread that generates test audio at realistic timing."""
        buffer_duration = self.config.buffer_size / self.config.sample_rate
        next_time = time.time()

        while not self._stop_event.is_set():
            current_time = time.time()

            if current_time >= next_time:
                timestamp = current_time - self.start_time
                buffer = self._generate_buffer()

                if self.callback:
                    self.callback(buffer, timestamp)

                next_time += buffer_duration

            # Sleep a bit to avoid busy waiting
            sleep_time = next_time - time.time()
            if sleep_time > 0:
                time.sleep(sleep_time * 0.5)

    def start(self, device_id: Optional[int] = None):
        """Start mock capture."""
        if self.is_running:
            return

        self.start_time = time.time()
        self._phase = 0.0
        self._stop_event.clear()

        self._thread = threading.Thread(target=self._capture_thread, daemon=True)
        self._thread.start()

        self.is_running = True

    def stop(self):
        """Stop mock capture."""
        if not self.is_running:
            return

        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=1.0)

        self.is_running = False

    def get_latency(self) -> float:
        """Mock latency."""
        return self.config.buffer_size / self.config.sample_rate * 1000

    def get_stats(self) -> dict:
        """Get mock stats."""
        return {
            "total_frames": 0,
            "dropped_frames": 0,
            "is_running": self.is_running,
            "latency_ms": self.get_latency(),
            "mock_mode": True,
            "test_frequency": self.test_frequency,
        }
