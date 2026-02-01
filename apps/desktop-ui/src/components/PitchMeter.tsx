import { useAudioStore } from '../store/audioStore';

interface PitchMeterProps {
  size?: 'small' | 'medium' | 'large';
  showFrequency?: boolean;
}

function PitchMeter({ size = 'large', showFrequency = true }: PitchMeterProps) {
  const { currentPitch } = useAudioStore();

  const isValid = currentPitch?.is_valid ?? false;
  const noteName = currentPitch?.note_name ?? '-';
  const octave = currentPitch?.octave ?? 0;
  const cents = currentPitch?.cents_offset ?? 0;
  const frequency = currentPitch?.frequency_hz ?? 0;
  const isStable = currentPitch?.is_stable ?? false;

  // Determine tuning status
  const getTuningStatus = () => {
    if (!isValid) return 'none';
    if (Math.abs(cents) <= 5) return 'perfect';
    if (Math.abs(cents) <= 15) return 'good';
    if (Math.abs(cents) <= 30) return 'fair';
    return 'off';
  };

  const tuningStatus = getTuningStatus();

  // Size classes
  const sizeClasses = {
    small: {
      note: 'text-4xl',
      octave: 'text-xl',
      container: 'w-32 h-32',
    },
    medium: {
      note: 'text-6xl',
      octave: 'text-2xl',
      container: 'w-48 h-48',
    },
    large: {
      note: 'text-8xl',
      octave: 'text-3xl',
      container: 'w-64 h-64',
    },
  };

  const classes = sizeClasses[size];

  // Glow color based on tuning
  const glowClass = {
    none: '',
    perfect: 'glow-green',
    good: 'glow-green',
    fair: 'glow-yellow',
    off: 'glow-red',
  }[tuningStatus];

  // Border color
  const borderColor = {
    none: 'border-notez-border',
    perfect: 'border-notez-accent',
    good: 'border-notez-accent',
    fair: 'border-notez-warning',
    off: 'border-notez-error',
  }[tuningStatus];

  return (
    <div className="flex flex-col items-center gap-4">
      {/* Main note display */}
      <div
        className={`${classes.container} rounded-full border-4 ${borderColor} ${glowClass}
                   flex items-center justify-center bg-notez-card transition-all duration-150`}
      >
        <div className="flex items-baseline note-display">
          <span
            className={`${classes.note} font-bold transition-opacity ${
              isValid ? 'opacity-100' : 'opacity-30'
            }`}
          >
            {noteName || '-'}
          </span>
          {isValid && (
            <span className={`${classes.octave} text-gray-400 ml-1`}>
              {octave}
            </span>
          )}
        </div>
      </div>

      {/* Frequency display */}
      {showFrequency && (
        <div className="text-gray-500 text-lg font-mono">
          {isValid ? `${frequency.toFixed(1)} Hz` : '---.- Hz'}
        </div>
      )}

      {/* Stability indicator */}
      {isValid && (
        <div className="flex items-center gap-2 text-sm">
          <div
            className={`w-2 h-2 rounded-full ${
              isStable ? 'bg-notez-accent' : 'bg-gray-600'
            }`}
          />
          <span className="text-gray-400">
            {isStable ? 'Stable' : 'Detecting...'}
          </span>
        </div>
      )}
    </div>
  );
}

export default PitchMeter;
