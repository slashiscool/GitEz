import { useState, useEffect, useCallback, useRef } from 'react';
import { useAudioStore } from '../store/audioStore';

interface MetronomeProps {
  compact?: boolean;
}

function Metronome({ compact = false }: MetronomeProps) {
  const { status, metronomeBpm, setBpm, startMetronome, stopMetronome } = useAudioStore();
  const [localBpm, setLocalBpm] = useState(metronomeBpm);
  const [beat, setBeat] = useState(0);
  const [isFlashing, setIsFlashing] = useState(false);
  const audioContextRef = useRef<AudioContext | null>(null);
  const nextBeatTimeRef = useRef(0);
  const intervalRef = useRef<number | null>(null);

  const isRunning = status?.metronome_enabled ?? false;

  // Initialize audio context
  useEffect(() => {
    audioContextRef.current = new AudioContext();
    return () => {
      audioContextRef.current?.close();
    };
  }, []);

  // Play click sound
  const playClick = useCallback((isDownbeat: boolean) => {
    const ctx = audioContextRef.current;
    if (!ctx) return;

    const oscillator = ctx.createOscillator();
    const gainNode = ctx.createGain();

    oscillator.connect(gainNode);
    gainNode.connect(ctx.destination);

    oscillator.frequency.value = isDownbeat ? 1000 : 800;
    oscillator.type = 'sine';

    gainNode.gain.setValueAtTime(0.3, ctx.currentTime);
    gainNode.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.05);

    oscillator.start(ctx.currentTime);
    oscillator.stop(ctx.currentTime + 0.05);

    // Visual flash
    setIsFlashing(true);
    setTimeout(() => setIsFlashing(false), 50);
  }, []);

  // Metronome loop
  useEffect(() => {
    if (!isRunning || !audioContextRef.current) {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
        intervalRef.current = null;
      }
      return;
    }

    const ctx = audioContextRef.current;
    const beatInterval = 60000 / localBpm;
    nextBeatTimeRef.current = ctx.currentTime * 1000;

    const tick = () => {
      const now = ctx.currentTime * 1000;

      while (nextBeatTimeRef.current < now + 100) {
        const isDownbeat = beat % 4 === 0;
        playClick(isDownbeat);
        setBeat((b) => (b + 1) % 4);
        nextBeatTimeRef.current += beatInterval;
      }
    };

    intervalRef.current = window.setInterval(tick, 25);

    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, [isRunning, localBpm, beat, playClick]);

  // Handle BPM change
  const handleBpmChange = (newBpm: number) => {
    const clamped = Math.max(40, Math.min(240, newBpm));
    setLocalBpm(clamped);
    if (isRunning) {
      setBpm(clamped);
    }
  };

  // Toggle metronome
  const toggle = () => {
    if (isRunning) {
      stopMetronome();
    } else {
      setBeat(0);
      startMetronome(localBpm);
    }
  };

  if (compact) {
    return (
      <div className="flex items-center gap-3">
        <button
          onClick={toggle}
          className={`w-10 h-10 rounded-full flex items-center justify-center transition-all ${
            isRunning
              ? 'bg-notez-accent text-black'
              : 'bg-notez-card border border-notez-border text-white'
          } ${isFlashing ? 'scale-110' : ''}`}
        >
          {isRunning ? '||' : '|>'}
        </button>
        <div className="text-lg font-mono">{localBpm}</div>
      </div>
    );
  }

  return (
    <div className="card flex flex-col items-center gap-4 p-6">
      <h3 className="text-lg font-semibold text-gray-300">Metronome</h3>

      {/* Beat indicators */}
      <div className="flex gap-2">
        {[0, 1, 2, 3].map((i) => (
          <div
            key={i}
            className={`w-4 h-4 rounded-full transition-all ${
              isRunning && beat === i
                ? i === 0
                  ? 'bg-notez-accent scale-125'
                  : 'bg-white scale-110'
                : 'bg-gray-700'
            }`}
          />
        ))}
      </div>

      {/* BPM display and controls */}
      <div className="flex items-center gap-4">
        <button
          onClick={() => handleBpmChange(localBpm - 5)}
          className="btn btn-secondary w-10 h-10"
        >
          -5
        </button>

        <div className="flex flex-col items-center">
          <input
            type="number"
            value={localBpm}
            onChange={(e) => handleBpmChange(parseInt(e.target.value) || 120)}
            className="w-20 text-center text-3xl font-bold bg-transparent border-none
                       text-white focus:outline-none"
          />
          <span className="text-sm text-gray-500">BPM</span>
        </div>

        <button
          onClick={() => handleBpmChange(localBpm + 5)}
          className="btn btn-secondary w-10 h-10"
        >
          +5
        </button>
      </div>

      {/* BPM slider */}
      <input
        type="range"
        min="40"
        max="240"
        value={localBpm}
        onChange={(e) => handleBpmChange(parseInt(e.target.value))}
        className="w-full h-2 bg-notez-border rounded-lg appearance-none cursor-pointer
                   [&::-webkit-slider-thumb]:appearance-none
                   [&::-webkit-slider-thumb]:w-4
                   [&::-webkit-slider-thumb]:h-4
                   [&::-webkit-slider-thumb]:bg-notez-accent
                   [&::-webkit-slider-thumb]:rounded-full
                   [&::-webkit-slider-thumb]:cursor-pointer"
      />

      {/* Start/Stop button */}
      <button
        onClick={toggle}
        className={`btn w-full ${isRunning ? 'bg-notez-error' : 'btn-primary'}`}
      >
        {isRunning ? 'Stop' : 'Start'}
      </button>
    </div>
  );
}

export default Metronome;
