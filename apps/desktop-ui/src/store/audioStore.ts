import { create } from 'zustand';

interface PitchData {
  frequency_hz: number;
  midi_note: number;
  note_name: string;
  octave: number;
  cents_offset: number;
  confidence: number;
  is_stable: boolean;
  rms_level: number;
  rms_db: number;
  timestamp: number;
  is_valid: boolean;
}

interface OnsetData {
  detected: boolean;
  strength: number;
  timestamp: number;
  timing_offset_ms: number | null;
  timing_quality: string | null;
}

interface AudioDevice {
  id: number;
  name: string;
  channels: number;
  default_sample_rate: number;
  is_default: boolean;
}

interface EngineStatus {
  is_running: boolean;
  current_device_id: number | null;
  sample_rate: number;
  buffer_size: number;
  latency_ms: number;
  metronome_enabled: boolean;
  metronome_bpm: number;
  mock_mode: boolean;
}

interface AudioState {
  // Connection state
  isConnected: boolean;
  ws: WebSocket | null;

  // Engine state
  status: EngineStatus | null;
  devices: AudioDevice[];

  // Real-time data
  currentPitch: PitchData | null;
  lastOnset: OnsetData | null;

  // Settings
  selectedDeviceId: number | null;
  metronomeBpm: number;

  // Actions
  connect: () => void;
  disconnect: () => void;
  startListening: (deviceId?: number) => void;
  stopListening: () => void;
  getDevices: () => void;
  setDevice: (deviceId: number) => void;
  startMetronome: (bpm?: number) => void;
  stopMetronome: () => void;
  setBpm: (bpm: number) => void;
}

const WS_URL = 'ws://127.0.0.1:8765/ws';

export const useAudioStore = create<AudioState>((set, get) => ({
  // Initial state
  isConnected: false,
  ws: null,
  status: null,
  devices: [],
  currentPitch: null,
  lastOnset: null,
  selectedDeviceId: null,
  metronomeBpm: 120,

  // Connect to WebSocket
  connect: () => {
    const { ws, isConnected } = get();

    if (isConnected && ws) {
      return;
    }

    const websocket = new WebSocket(WS_URL);

    websocket.onopen = () => {
      console.log('Connected to audio engine');
      set({ isConnected: true, ws: websocket });

      // Get devices on connect
      websocket.send(JSON.stringify({ type: 'get_devices' }));
      websocket.send(JSON.stringify({ type: 'get_status' }));
    };

    websocket.onclose = () => {
      console.log('Disconnected from audio engine');
      set({ isConnected: false, ws: null });

      // Attempt reconnect after 2 seconds
      setTimeout(() => {
        const { isConnected } = get();
        if (!isConnected) {
          get().connect();
        }
      }, 2000);
    };

    websocket.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    websocket.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data);
        handleMessage(message, set);
      } catch (e) {
        console.error('Failed to parse message:', e);
      }
    };

    set({ ws: websocket });
  },

  // Disconnect
  disconnect: () => {
    const { ws } = get();
    if (ws) {
      ws.close();
      set({ ws: null, isConnected: false });
    }
  },

  // Start listening
  startListening: (deviceId?: number) => {
    const { ws, isConnected, selectedDeviceId } = get();
    if (!isConnected || !ws) return;

    const device = deviceId ?? selectedDeviceId;
    ws.send(JSON.stringify({
      type: 'start_listening',
      payload: { device_id: device }
    }));
  },

  // Stop listening
  stopListening: () => {
    const { ws, isConnected } = get();
    if (!isConnected || !ws) return;

    ws.send(JSON.stringify({ type: 'stop_listening' }));
  },

  // Get devices
  getDevices: () => {
    const { ws, isConnected } = get();
    if (!isConnected || !ws) return;

    ws.send(JSON.stringify({ type: 'get_devices' }));
  },

  // Set device
  setDevice: (deviceId: number) => {
    const { ws, isConnected } = get();
    set({ selectedDeviceId: deviceId });

    if (!isConnected || !ws) return;

    ws.send(JSON.stringify({
      type: 'set_device',
      payload: { device_id: deviceId }
    }));
  },

  // Start metronome
  startMetronome: (bpm?: number) => {
    const { ws, isConnected, metronomeBpm } = get();
    if (!isConnected || !ws) return;

    const targetBpm = bpm ?? metronomeBpm;
    ws.send(JSON.stringify({
      type: 'start_metronome',
      payload: { bpm: targetBpm }
    }));
    set({ metronomeBpm: targetBpm });
  },

  // Stop metronome
  stopMetronome: () => {
    const { ws, isConnected } = get();
    if (!isConnected || !ws) return;

    ws.send(JSON.stringify({ type: 'stop_metronome' }));
  },

  // Set BPM
  setBpm: (bpm: number) => {
    const { ws, isConnected } = get();
    set({ metronomeBpm: bpm });

    if (!isConnected || !ws) return;

    ws.send(JSON.stringify({
      type: 'set_bpm',
      payload: { bpm }
    }));
  },
}));

function handleMessage(
  message: { type: string; payload: Record<string, unknown> },
  set: (state: Partial<AudioState>) => void
) {
  switch (message.type) {
    case 'pitch_data':
      set({ currentPitch: message.payload as unknown as PitchData });
      break;

    case 'onset_detected':
      set({ lastOnset: message.payload as unknown as OnsetData });
      break;

    case 'device_list':
      set({ devices: (message.payload as { devices: AudioDevice[] }).devices });
      break;

    case 'engine_status':
      set({ status: message.payload as unknown as EngineStatus });
      break;

    case 'error':
      console.error('Engine error:', message.payload);
      break;

    default:
      console.log('Unknown message type:', message.type);
  }
}
