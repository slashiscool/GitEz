import { useState } from 'react';
import { useAudioStore } from '../store/audioStore';
import DeviceSelector from '../components/DeviceSelector';

function Settings() {
  const { isConnected, status, devices, selectedDeviceId } = useAudioStore();

  const [tuningRef, setTuningRef] = useState(440);
  const [noiseGate, setNoiseGate] = useState(-50);
  const [bufferSize, setBufferSize] = useState(1024);
  const [debugMode, setDebugMode] = useState(false);

  return (
    <div className="p-6 max-w-4xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold">Settings</h1>

      {/* Audio Input */}
      <section>
        <h2 className="text-xl font-semibold mb-4 text-gray-300">Audio Input</h2>
        <DeviceSelector />
      </section>

      {/* Tuning Settings */}
      <section className="card">
        <h2 className="text-xl font-semibold mb-4 text-gray-300">Tuning</h2>

        <div className="space-y-4">
          <div>
            <label className="block text-sm text-gray-400 mb-2">
              Reference Frequency (A4)
            </label>
            <div className="flex items-center gap-4">
              <input
                type="range"
                min="430"
                max="450"
                value={tuningRef}
                onChange={(e) => setTuningRef(parseInt(e.target.value))}
                className="flex-1 h-2 bg-notez-border rounded-lg appearance-none cursor-pointer
                          [&::-webkit-slider-thumb]:appearance-none
                          [&::-webkit-slider-thumb]:w-4
                          [&::-webkit-slider-thumb]:h-4
                          [&::-webkit-slider-thumb]:bg-notez-accent
                          [&::-webkit-slider-thumb]:rounded-full"
              />
              <span className="w-20 text-right font-mono">{tuningRef} Hz</span>
            </div>
            <div className="flex justify-between text-xs text-gray-600 mt-1">
              <span>430 Hz</span>
              <span>440 Hz (Standard)</span>
              <span>450 Hz</span>
            </div>
          </div>

          <div className="flex gap-2">
            <button
              onClick={() => setTuningRef(440)}
              className={`btn ${tuningRef === 440 ? 'btn-primary' : 'btn-secondary'}`}
            >
              Standard (440)
            </button>
            <button
              onClick={() => setTuningRef(432)}
              className={`btn ${tuningRef === 432 ? 'btn-primary' : 'btn-secondary'}`}
            >
              432 Hz
            </button>
            <button
              onClick={() => setTuningRef(442)}
              className={`btn ${tuningRef === 442 ? 'btn-primary' : 'btn-secondary'}`}
            >
              Orchestra (442)
            </button>
          </div>
        </div>
      </section>

      {/* Audio Processing */}
      <section className="card">
        <h2 className="text-xl font-semibold mb-4 text-gray-300">Audio Processing</h2>

        <div className="space-y-4">
          <div>
            <label className="block text-sm text-gray-400 mb-2">
              Noise Gate Threshold
            </label>
            <div className="flex items-center gap-4">
              <input
                type="range"
                min="-80"
                max="-20"
                value={noiseGate}
                onChange={(e) => setNoiseGate(parseInt(e.target.value))}
                className="flex-1 h-2 bg-notez-border rounded-lg appearance-none cursor-pointer
                          [&::-webkit-slider-thumb]:appearance-none
                          [&::-webkit-slider-thumb]:w-4
                          [&::-webkit-slider-thumb]:h-4
                          [&::-webkit-slider-thumb]:bg-notez-accent
                          [&::-webkit-slider-thumb]:rounded-full"
              />
              <span className="w-20 text-right font-mono">{noiseGate} dB</span>
            </div>
            <p className="text-xs text-gray-600 mt-1">
              Signals below this threshold will be ignored (lower = more sensitive)
            </p>
          </div>

          <div>
            <label className="block text-sm text-gray-400 mb-2">
              Buffer Size
            </label>
            <div className="flex gap-2">
              {[256, 512, 1024, 2048].map((size) => (
                <button
                  key={size}
                  onClick={() => setBufferSize(size)}
                  className={`btn ${bufferSize === size ? 'btn-primary' : 'btn-secondary'}`}
                >
                  {size}
                </button>
              ))}
            </div>
            <p className="text-xs text-gray-600 mt-2">
              Smaller = lower latency but more CPU. Larger = more stable.
            </p>
          </div>
        </div>
      </section>

      {/* Debug Mode */}
      <section className="card">
        <h2 className="text-xl font-semibold mb-4 text-gray-300">Developer</h2>

        <div className="space-y-4">
          <label className="flex items-center justify-between cursor-pointer">
            <div>
              <span className="text-white">Debug Mode</span>
              <p className="text-sm text-gray-500">
                Use mock audio for testing (no real microphone needed)
              </p>
            </div>
            <div
              className={`w-12 h-6 rounded-full p-1 transition-colors ${
                debugMode ? 'bg-notez-accent' : 'bg-notez-border'
              }`}
              onClick={() => setDebugMode(!debugMode)}
            >
              <div
                className={`w-4 h-4 rounded-full bg-white transition-transform ${
                  debugMode ? 'translate-x-6' : ''
                }`}
              />
            </div>
          </label>

          {status?.mock_mode && (
            <div className="p-3 bg-yellow-500/20 border border-yellow-500/50 rounded-lg">
              <p className="text-yellow-400 text-sm">
                Currently running in debug mode with mock audio.
                Restart the audio engine to use real audio.
              </p>
            </div>
          )}
        </div>
      </section>

      {/* System Info */}
      <section className="card">
        <h2 className="text-xl font-semibold mb-4 text-gray-300">System Info</h2>

        <div className="space-y-2 text-sm">
          <InfoRow label="Connection" value={isConnected ? 'Connected' : 'Disconnected'} />
          <InfoRow label="Engine Status" value={status?.is_running ? 'Running' : 'Stopped'} />
          <InfoRow label="Sample Rate" value={`${status?.sample_rate ?? '-'} Hz`} />
          <InfoRow label="Buffer Size" value={`${status?.buffer_size ?? '-'} samples`} />
          <InfoRow label="Latency" value={`${status?.latency_ms?.toFixed(1) ?? '-'} ms`} />
          <InfoRow label="Audio Devices" value={`${devices.length} found`} />
          <InfoRow
            label="Selected Device"
            value={
              selectedDeviceId !== null
                ? devices.find((d) => d.id === selectedDeviceId)?.name ?? 'Unknown'
                : 'None'
            }
          />
        </div>
      </section>

      {/* About */}
      <section className="card">
        <h2 className="text-xl font-semibold mb-4 text-gray-300">About</h2>
        <div className="text-gray-400">
          <p className="text-white font-semibold">NotEz v0.1.0</p>
          <p className="mt-2">
            A desktop guitar learning application with real-time pitch detection
            and interactive practice.
          </p>
          <p className="mt-4 text-sm">
            Built with Tauri, React, and Python
          </p>
        </div>
      </section>
    </div>
  );
}

interface InfoRowProps {
  label: string;
  value: string;
}

function InfoRow({ label, value }: InfoRowProps) {
  return (
    <div className="flex justify-between">
      <span className="text-gray-500">{label}</span>
      <span className="text-white font-mono">{value}</span>
    </div>
  );
}

export default Settings;
