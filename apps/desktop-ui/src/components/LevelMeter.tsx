import { useAudioStore } from '../store/audioStore';

interface LevelMeterProps {
  orientation?: 'horizontal' | 'vertical';
  size?: 'small' | 'medium' | 'large';
}

function LevelMeter({ orientation = 'vertical', size = 'medium' }: LevelMeterProps) {
  const { currentPitch } = useAudioStore();

  const rmsDb = currentPitch?.rms_db ?? -60;

  // Normalize dB to 0-100% (-60 dB to 0 dB range)
  const normalizedLevel = Math.max(0, Math.min(100, ((rmsDb + 60) / 60) * 100));

  // Determine color segments
  const getSegmentColor = (threshold: number) => {
    if (normalizedLevel >= threshold) {
      if (threshold >= 90) return 'bg-notez-error';
      if (threshold >= 70) return 'bg-notez-warning';
      return 'bg-notez-accent';
    }
    return 'bg-gray-700';
  };

  // Size configurations
  const sizeConfig = {
    small: { segments: 10, gap: 1, segmentSize: 4 },
    medium: { segments: 20, gap: 1, segmentSize: 6 },
    large: { segments: 30, gap: 2, segmentSize: 8 },
  };

  const config = sizeConfig[size];
  const segments = Array.from({ length: config.segments }, (_, i) =>
    ((i + 1) / config.segments) * 100
  );

  if (orientation === 'horizontal') {
    return (
      <div className="flex flex-col gap-1">
        <div
          className="flex items-center gap-px"
          style={{ height: config.segmentSize }}
        >
          {segments.map((threshold, i) => (
            <div
              key={i}
              className={`flex-1 h-full rounded-sm transition-colors duration-75 ${getSegmentColor(
                threshold
              )}`}
            />
          ))}
        </div>
        <div className="flex justify-between text-xs text-gray-500">
          <span>-60</span>
          <span>-30</span>
          <span>0 dB</span>
        </div>
      </div>
    );
  }

  return (
    <div className="flex gap-2 items-end">
      <div
        className="flex flex-col-reverse gap-px"
        style={{ width: config.segmentSize }}
      >
        {segments.map((threshold, i) => (
          <div
            key={i}
            className={`w-full rounded-sm transition-colors duration-75 ${getSegmentColor(
              threshold
            )}`}
            style={{ height: config.segmentSize }}
          />
        ))}
      </div>
      <div className="flex flex-col justify-between text-xs text-gray-500 h-full">
        <span>0</span>
        <span>-30</span>
        <span>-60</span>
      </div>
    </div>
  );
}

export default LevelMeter;
