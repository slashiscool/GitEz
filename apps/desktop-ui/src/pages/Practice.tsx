import { useEffect } from 'react';
import { useAudioStore } from '../store/audioStore';
import PitchMeter from '../components/PitchMeter';
import CentsIndicator from '../components/CentsIndicator';
import LevelMeter from '../components/LevelMeter';
import Metronome from '../components/Metronome';

function Practice() {
  const { isConnected, status, startListening, stopListening } = useAudioStore();

  const isListening = status?.is_running ?? false;

  // Start listening when entering practice mode
  useEffect(() => {
    if (isConnected && !isListening) {
      startListening();
    }

    return () => {
      // Optionally stop when leaving
      // stopListening();
    };
  }, [isConnected]);

  return (
    <div className="h-full flex">
      {/* Main practice area */}
      <div className="flex-1 flex flex-col items-center justify-center p-8">
        {/* Start/Stop button */}
        <div className="mb-8">
          <button
            onClick={() => (isListening ? stopListening() : startListening())}
            disabled={!isConnected}
            className={`btn text-lg px-8 py-3 ${
              isListening ? 'bg-notez-error' : 'btn-primary'
            } ${!isConnected ? 'opacity-50 cursor-not-allowed' : ''}`}
          >
            {isListening ? 'Stop Listening' : 'Start Listening'}
          </button>
        </div>

        {/* Pitch display */}
        <div className="mb-8">
          <PitchMeter size="large" showFrequency={true} />
        </div>

        {/* Cents indicator */}
        <div className="mb-8">
          <CentsIndicator width={500} showLabels={true} />
        </div>

        {/* Tuning tips */}
        <TuningTips />
      </div>

      {/* Sidebar */}
      <div className="w-80 border-l border-notez-border p-6 space-y-6 bg-notez-card/50">
        {/* Level meter */}
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-300 mb-4">Input Level</h3>
          <div className="flex justify-center">
            <LevelMeter orientation="horizontal" size="large" />
          </div>
        </div>

        {/* Metronome */}
        <Metronome compact={false} />

        {/* Note reference */}
        <NoteReference />
      </div>
    </div>
  );
}

function TuningTips() {
  const { currentPitch } = useAudioStore();

  if (!currentPitch?.is_valid) {
    return (
      <div className="text-gray-500 text-center">
        <p>Play a note on your guitar</p>
        <p className="text-sm mt-1">Make sure your audio device is selected in Settings</p>
      </div>
    );
  }

  const cents = currentPitch.cents_offset;

  if (Math.abs(cents) <= 5) {
    return (
      <div className="text-notez-accent text-center text-xl font-semibold">
        Perfect! The note is in tune.
      </div>
    );
  }

  if (Math.abs(cents) <= 15) {
    return (
      <div className="text-notez-accent text-center">
        <p className="text-lg font-semibold">Very close!</p>
        <p className="text-gray-400">
          {cents < 0 ? 'Tune up slightly' : 'Tune down slightly'}
        </p>
      </div>
    );
  }

  return (
    <div className="text-notez-warning text-center">
      <p className="text-lg font-semibold">
        {cents < 0 ? 'Too flat' : 'Too sharp'}
      </p>
      <p className="text-gray-400">
        {cents < 0 ? 'Tune up' : 'Tune down'} by about {Math.abs(cents).toFixed(0)} cents
      </p>
    </div>
  );
}

function NoteReference() {
  // Standard guitar tuning reference frequencies
  const guitarStrings = [
    { string: '1st (E)', note: 'E4', freq: 329.63 },
    { string: '2nd (B)', note: 'B3', freq: 246.94 },
    { string: '3rd (G)', note: 'G3', freq: 196.00 },
    { string: '4th (D)', note: 'D3', freq: 146.83 },
    { string: '5th (A)', note: 'A2', freq: 110.00 },
    { string: '6th (E)', note: 'E2', freq: 82.41 },
  ];

  return (
    <div className="card">
      <h3 className="text-lg font-semibold text-gray-300 mb-4">Standard Tuning</h3>
      <div className="space-y-2">
        {guitarStrings.map((s) => (
          <div
            key={s.string}
            className="flex items-center justify-between text-sm"
          >
            <span className="text-gray-400">{s.string}</span>
            <span className="text-white font-mono">{s.note}</span>
            <span className="text-gray-500">{s.freq.toFixed(2)} Hz</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export default Practice;
