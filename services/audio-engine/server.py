"""
WebSocket server for IPC between the audio engine and frontend.
"""

import asyncio
import json
import logging
from typing import Set, Optional
import time

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from config import AudioConfig, get_config, set_config
from engine import AudioEngine, PitchResult, OnsetResult

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manage WebSocket connections."""

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"Client connected. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)
        logger.info(f"Client disconnected. Total: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """Send message to all connected clients."""
        if not self.active_connections:
            return

        message_json = json.dumps(message)
        disconnected = set()

        for connection in self.active_connections:
            try:
                await connection.send_text(message_json)
            except Exception:
                disconnected.add(connection)

        # Clean up disconnected
        for conn in disconnected:
            self.active_connections.discard(conn)

    async def send_to(self, websocket: WebSocket, message: dict):
        """Send message to specific client."""
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logger.error(f"Failed to send message: {e}")


# Create FastAPI app
app = FastAPI(title="NotEz Audio Engine", version="0.1.0")

# Add CORS middleware for Tauri
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Tauri uses tauri:// protocol
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
manager = ConnectionManager()
engine: Optional[AudioEngine] = None
broadcast_queue: asyncio.Queue = asyncio.Queue()


def on_pitch_detected(result: PitchResult):
    """Callback when pitch is detected."""
    message = {
        "type": "pitch_data",
        "payload": result.to_dict(),
        "timestamp": time.time(),
    }
    try:
        broadcast_queue.put_nowait(message)
    except asyncio.QueueFull:
        pass  # Drop if queue is full


def on_onset_detected(result: OnsetResult):
    """Callback when onset is detected."""
    if result.detected:
        message = {
            "type": "onset_detected",
            "payload": result.to_dict(),
            "timestamp": time.time(),
        }
        try:
            broadcast_queue.put_nowait(message)
        except asyncio.QueueFull:
            pass


def on_audio_level(rms: float, db: float):
    """Callback for audio level updates."""
    # Only send level updates periodically to reduce traffic
    # This is handled by rate limiting in the broadcast task
    pass


async def broadcast_task():
    """Background task to broadcast messages to all clients."""
    while True:
        try:
            message = await asyncio.wait_for(
                broadcast_queue.get(),
                timeout=0.1
            )
            await manager.broadcast(message)
        except asyncio.TimeoutError:
            continue
        except Exception as e:
            logger.error(f"Broadcast error: {e}")


@app.on_event("startup")
async def startup():
    """Initialize the audio engine on startup."""
    global engine

    config = get_config()
    use_mock = config.debug_mode

    engine = AudioEngine(
        config=config,
        use_mock=use_mock,
        on_pitch=on_pitch_detected,
        on_onset=on_onset_detected,
        on_level=on_audio_level,
    )

    # Start broadcast task
    asyncio.create_task(broadcast_task())

    logger.info(f"Audio engine initialized (mock={use_mock})")


@app.on_event("shutdown")
async def shutdown():
    """Clean up on shutdown."""
    global engine
    if engine:
        engine.stop()


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "ok", "name": "NotEz Audio Engine"}


@app.get("/status")
async def get_status():
    """Get engine status."""
    if engine:
        return engine.get_status()
    return {"error": "Engine not initialized"}


@app.get("/devices")
async def get_devices():
    """Get available audio devices."""
    if engine:
        return {"devices": engine.get_devices()}
    return {"error": "Engine not initialized"}


@app.post("/start")
async def start_engine(device_id: Optional[int] = None):
    """Start the audio engine."""
    if engine:
        engine.start(device_id)
        return {"status": "started"}
    return {"error": "Engine not initialized"}


@app.post("/stop")
async def stop_engine():
    """Stop the audio engine."""
    if engine:
        engine.stop()
        return {"status": "stopped"}
    return {"error": "Engine not initialized"}


@app.post("/device/{device_id}")
async def set_device(device_id: int):
    """Set the audio device."""
    if engine:
        engine.set_device(device_id)
        return {"status": "ok", "device_id": device_id}
    return {"error": "Engine not initialized"}


@app.post("/metronome/start")
async def start_metronome(bpm: float = 120.0):
    """Start the metronome."""
    if engine:
        engine.start_metronome(bpm)
        return {"status": "started", "bpm": bpm}
    return {"error": "Engine not initialized"}


@app.post("/metronome/stop")
async def stop_metronome():
    """Stop the metronome."""
    if engine:
        engine.stop_metronome()
        return {"status": "stopped"}
    return {"error": "Engine not initialized"}


@app.post("/metronome/bpm/{bpm}")
async def set_bpm(bpm: float):
    """Set metronome BPM."""
    if engine:
        engine.set_bpm(bpm)
        return {"status": "ok", "bpm": bpm}
    return {"error": "Engine not initialized"}


@app.post("/config")
async def update_config(config_update: dict):
    """Update engine configuration."""
    if engine:
        engine.update_config(**config_update)
        return {"status": "ok", "config": engine.config.to_dict()}
    return {"error": "Engine not initialized"}


@app.post("/mock/frequency/{frequency}")
async def set_mock_frequency(frequency: float):
    """Set mock test frequency (debug mode only)."""
    if engine and engine.use_mock:
        engine.set_mock_frequency(frequency)
        return {"status": "ok", "frequency": frequency}
    return {"error": "Not in mock mode"}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time communication.

    Messages from client:
    - {"type": "start_listening", "payload": {"device_id": optional}}
    - {"type": "stop_listening"}
    - {"type": "get_devices"}
    - {"type": "set_device", "payload": {"device_id": int}}
    - {"type": "set_config", "payload": {...}}
    - {"type": "start_metronome", "payload": {"bpm": float}}
    - {"type": "stop_metronome"}
    - {"type": "get_status"}

    Messages to client:
    - {"type": "pitch_data", "payload": {...}}
    - {"type": "onset_detected", "payload": {...}}
    - {"type": "device_list", "payload": {"devices": [...]}}
    - {"type": "engine_status", "payload": {...}}
    - {"type": "error", "payload": {"message": str}}
    """
    await manager.connect(websocket)

    try:
        while True:
            data = await websocket.receive_text()

            try:
                message = json.loads(data)
                msg_type = message.get("type", "")
                payload = message.get("payload", {})

                response = await handle_message(msg_type, payload)

                if response:
                    await manager.send_to(websocket, response)

            except json.JSONDecodeError:
                await manager.send_to(websocket, {
                    "type": "error",
                    "payload": {"message": "Invalid JSON"},
                })
            except Exception as e:
                logger.error(f"Error handling message: {e}")
                await manager.send_to(websocket, {
                    "type": "error",
                    "payload": {"message": str(e)},
                })

    except WebSocketDisconnect:
        manager.disconnect(websocket)


async def handle_message(msg_type: str, payload: dict) -> Optional[dict]:
    """Handle incoming WebSocket message."""
    global engine

    if not engine:
        return {"type": "error", "payload": {"message": "Engine not initialized"}}

    if msg_type == "start_listening":
        device_id = payload.get("device_id")
        engine.start(device_id)
        return {"type": "engine_status", "payload": engine.get_status()}

    elif msg_type == "stop_listening":
        engine.stop()
        return {"type": "engine_status", "payload": engine.get_status()}

    elif msg_type == "get_devices":
        return {"type": "device_list", "payload": {"devices": engine.get_devices()}}

    elif msg_type == "set_device":
        device_id = payload.get("device_id")
        if device_id is not None:
            engine.set_device(device_id)
        return {"type": "engine_status", "payload": engine.get_status()}

    elif msg_type == "set_config":
        engine.update_config(**payload)
        return {"type": "engine_status", "payload": engine.get_status()}

    elif msg_type == "start_metronome":
        bpm = payload.get("bpm", 120.0)
        engine.start_metronome(bpm)
        return {"type": "engine_status", "payload": engine.get_status()}

    elif msg_type == "stop_metronome":
        engine.stop_metronome()
        return {"type": "engine_status", "payload": engine.get_status()}

    elif msg_type == "set_bpm":
        bpm = payload.get("bpm", 120.0)
        engine.set_bpm(bpm)
        return {"type": "engine_status", "payload": engine.get_status()}

    elif msg_type == "get_status":
        return {"type": "engine_status", "payload": engine.get_status()}

    elif msg_type == "set_mock_frequency":
        frequency = payload.get("frequency", 440.0)
        engine.set_mock_frequency(frequency)
        return None

    return None


def run_server(host: str = "127.0.0.1", port: int = 8765, debug: bool = False):
    """Run the WebSocket server."""
    config = get_config()
    config.debug_mode = debug
    set_config(config)

    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info" if debug else "warning",
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="NotEz Audio Engine Server")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8765, help="Port to bind to")
    parser.add_argument("--debug", action="store_true", help="Enable debug mode (mock audio)")

    args = parser.parse_args()

    run_server(host=args.host, port=args.port, debug=args.debug)
