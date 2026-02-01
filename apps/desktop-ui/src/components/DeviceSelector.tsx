import { useAudioStore } from '../store/audioStore';

interface DeviceSelectorProps {
  onDeviceSelect?: (deviceId: number) => void;
}

function DeviceSelector({ onDeviceSelect }: DeviceSelectorProps) {
  const { devices, selectedDeviceId, setDevice, getDevices } = useAudioStore();

  const handleSelect = (deviceId: number) => {
    setDevice(deviceId);
    onDeviceSelect?.(deviceId);
  };

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-300">Audio Input</h3>
        <button
          onClick={getDevices}
          className="text-sm text-notez-accent hover:text-notez-accent-dim"
        >
          Refresh
        </button>
      </div>

      {devices.length === 0 ? (
        <div className="text-gray-500 text-sm py-4 text-center">
          No audio devices found
        </div>
      ) : (
        <div className="space-y-2">
          {devices.map((device) => (
            <button
              key={device.id}
              onClick={() => handleSelect(device.id)}
              className={`w-full p-3 rounded-lg text-left transition-all ${
                selectedDeviceId === device.id
                  ? 'bg-notez-accent/20 border border-notez-accent'
                  : 'bg-notez-bg border border-notez-border hover:border-gray-500'
              }`}
            >
              <div className="flex items-center justify-between">
                <div>
                  <div className="font-medium text-white">{device.name}</div>
                  <div className="text-xs text-gray-500">
                    {device.channels} ch | {device.default_sample_rate.toFixed(0)} Hz
                  </div>
                </div>
                {device.is_default && (
                  <span className="text-xs bg-notez-border px-2 py-1 rounded text-gray-400">
                    Default
                  </span>
                )}
                {selectedDeviceId === device.id && (
                  <div className="w-3 h-3 bg-notez-accent rounded-full" />
                )}
              </div>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

export default DeviceSelector;
