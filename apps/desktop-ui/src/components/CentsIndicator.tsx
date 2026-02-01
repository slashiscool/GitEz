import { useAudioStore } from '../store/audioStore';

interface CentsIndicatorProps {
  width?: number;
  showLabels?: boolean;
}

function CentsIndicator({ width = 400, showLabels = true }: CentsIndicatorProps) {
  const { currentPitch } = useAudioStore();

  const isValid = currentPitch?.is_valid ?? false;
  const cents = currentPitch?.cents_offset ?? 0;

  // Clamp cents to display range (-50 to +50)
  const clampedCents = Math.max(-50, Math.min(50, cents));

  // Calculate position (0 to 100%)
  const position = ((clampedCents + 50) / 100) * 100;

  // Determine color based on cents deviation
  const getColor = () => {
    if (!isValid) return 'bg-gray-600';
    if (Math.abs(cents) <= 5) return 'bg-notez-accent';
    if (Math.abs(cents) <= 15) return 'bg-notez-accent';
    if (Math.abs(cents) <= 30) return 'bg-notez-warning';
    return 'bg-notez-error';
  };

  return (
    <div className="flex flex-col items-center gap-2" style={{ width }}>
      {/* Labels */}
      {showLabels && (
        <div className="w-full flex justify-between text-sm text-gray-500 px-2">
          <span>Flat</span>
          <span>In Tune</span>
          <span>Sharp</span>
        </div>
      )}

      {/* Meter bar */}
      <div className="relative w-full h-6 rounded-full overflow-hidden">
        {/* Background gradient */}
        <div className="absolute inset-0 pitch-meter-gradient opacity-30" />

        {/* Center line */}
        <div className="absolute left-1/2 top-0 bottom-0 w-0.5 bg-white/50 -translate-x-1/2" />

        {/* Indicator */}
        <div
          className={`absolute top-1 bottom-1 w-3 rounded-full ${getColor()}
                     shadow-lg transition-all duration-75`}
          style={{
            left: `calc(${position}% - 6px)`,
            opacity: isValid ? 1 : 0.3,
          }}
        />

        {/* Tick marks */}
        <div className="absolute inset-0 flex justify-between items-center px-2">
          {[-50, -25, 0, 25, 50].map((tick) => (
            <div
              key={tick}
              className={`w-0.5 ${tick === 0 ? 'h-4 bg-white/60' : 'h-2 bg-white/30'}`}
            />
          ))}
        </div>
      </div>

      {/* Cents value */}
      <div className="flex items-center gap-2">
        <span
          className={`text-2xl font-mono font-bold ${
            isValid ? 'text-white' : 'text-gray-600'
          }`}
        >
          {isValid ? (cents >= 0 ? '+' : '') + cents.toFixed(0) : '---'}
        </span>
        <span className="text-gray-500 text-sm">cents</span>
      </div>

      {/* Tuning guidance */}
      {isValid && Math.abs(cents) > 5 && (
        <div className="text-sm text-gray-400">
          {cents < 0 ? 'Tune up' : 'Tune down'}
        </div>
      )}
    </div>
  );
}

export default CentsIndicator;
