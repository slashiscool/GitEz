import { useState } from 'react';
import { useExerciseStore } from '../store/exerciseStore';
import { useAudioStore } from '../store/audioStore';

// Sample exercises (would normally be loaded from JSON files)
const SAMPLE_EXERCISES = [
  {
    id: 'beginner-open-strings-01',
    title: 'Open String Basics',
    description: 'Learn to play and recognize the six open strings',
    mode: 'note',
    difficulty: 'beginner',
    bpm: 60,
    time_signature: [4, 4] as [number, number],
    targets: [
      { note_name: 'E', octave: 2, duration_beats: 4, pitch_tolerance_cents: 30, timing_tolerance_ms: 200, stability_required: true, hint: '6th string' },
      { note_name: 'A', octave: 2, duration_beats: 4, pitch_tolerance_cents: 30, timing_tolerance_ms: 200, stability_required: true, hint: '5th string' },
      { note_name: 'D', octave: 3, duration_beats: 4, pitch_tolerance_cents: 30, timing_tolerance_ms: 200, stability_required: true, hint: '4th string' },
      { note_name: 'G', octave: 3, duration_beats: 4, pitch_tolerance_cents: 30, timing_tolerance_ms: 200, stability_required: true, hint: '3rd string' },
      { note_name: 'B', octave: 3, duration_beats: 4, pitch_tolerance_cents: 30, timing_tolerance_ms: 200, stability_required: true, hint: '2nd string' },
      { note_name: 'E', octave: 4, duration_beats: 4, pitch_tolerance_cents: 30, timing_tolerance_ms: 200, stability_required: true, hint: '1st string' },
    ],
    scoring_rules: { pitch_weight: 0.6, timing_weight: 0.2, stability_weight: 0.2, pass_threshold: 0.7 },
  },
  {
    id: 'beginner-first-notes-01',
    title: 'First Fretted Notes',
    description: 'Learn F on 1st string and C on 2nd string',
    mode: 'note',
    difficulty: 'beginner',
    bpm: 60,
    time_signature: [4, 4] as [number, number],
    targets: [
      { note_name: 'E', octave: 4, duration_beats: 4, pitch_tolerance_cents: 25, timing_tolerance_ms: 200, stability_required: true, hint: '1st string open' },
      { note_name: 'F', octave: 4, duration_beats: 4, pitch_tolerance_cents: 25, timing_tolerance_ms: 200, stability_required: true, hint: '1st string, 1st fret' },
      { note_name: 'G', octave: 4, duration_beats: 4, pitch_tolerance_cents: 25, timing_tolerance_ms: 200, stability_required: true, hint: '1st string, 3rd fret' },
    ],
    scoring_rules: { pitch_weight: 0.6, timing_weight: 0.2, stability_weight: 0.2, pass_threshold: 0.7 },
  },
  {
    id: 'scale-c-major-01',
    title: 'C Major Scale',
    description: 'Play the C major scale in open position',
    mode: 'scale',
    difficulty: 'intermediate',
    bpm: 80,
    time_signature: [4, 4] as [number, number],
    targets: [
      { note_name: 'C', octave: 3, duration_beats: 1, pitch_tolerance_cents: 20, timing_tolerance_ms: 100, stability_required: true, hint: '5th string, 3rd fret' },
      { note_name: 'D', octave: 3, duration_beats: 1, pitch_tolerance_cents: 20, timing_tolerance_ms: 100, stability_required: true, hint: '4th string open' },
      { note_name: 'E', octave: 3, duration_beats: 1, pitch_tolerance_cents: 20, timing_tolerance_ms: 100, stability_required: true, hint: '4th string, 2nd fret' },
      { note_name: 'F', octave: 3, duration_beats: 1, pitch_tolerance_cents: 20, timing_tolerance_ms: 100, stability_required: true, hint: '4th string, 3rd fret' },
      { note_name: 'G', octave: 3, duration_beats: 1, pitch_tolerance_cents: 20, timing_tolerance_ms: 100, stability_required: true, hint: '3rd string open' },
      { note_name: 'A', octave: 3, duration_beats: 1, pitch_tolerance_cents: 20, timing_tolerance_ms: 100, stability_required: true, hint: '3rd string, 2nd fret' },
      { note_name: 'B', octave: 3, duration_beats: 1, pitch_tolerance_cents: 20, timing_tolerance_ms: 100, stability_required: true, hint: '2nd string open' },
      { note_name: 'C', octave: 4, duration_beats: 1, pitch_tolerance_cents: 20, timing_tolerance_ms: 100, stability_required: true, hint: '2nd string, 1st fret' },
    ],
    scoring_rules: { pitch_weight: 0.5, timing_weight: 0.3, stability_weight: 0.2, pass_threshold: 0.75 },
  },
];

function Exercises() {
  const [selectedExercise, setSelectedExercise] = useState<typeof SAMPLE_EXERCISES[0] | null>(null);
  const [filter, setFilter] = useState<'all' | 'beginner' | 'intermediate' | 'advanced'>('all');
  const { exerciseHistory } = useExerciseStore();

  const filteredExercises = SAMPLE_EXERCISES.filter(
    (ex) => filter === 'all' || ex.difficulty === filter
  );

  return (
    <div className="h-full flex">
      {/* Exercise list */}
      <div className="w-96 border-r border-notez-border p-6 overflow-auto">
        <h1 className="text-2xl font-bold mb-4">Exercises</h1>

        {/* Filter tabs */}
        <div className="flex gap-2 mb-6">
          {(['all', 'beginner', 'intermediate', 'advanced'] as const).map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`px-3 py-1 rounded-lg text-sm capitalize ${
                filter === f
                  ? 'bg-notez-accent text-black'
                  : 'bg-notez-card text-gray-400 hover:text-white'
              }`}
            >
              {f}
            </button>
          ))}
        </div>

        {/* Exercise cards */}
        <div className="space-y-3">
          {filteredExercises.map((exercise) => {
            const history = exerciseHistory[exercise.id] || [];
            const bestScore = history.length > 0
              ? Math.max(...history.map((r) => r.overallScore))
              : null;

            return (
              <button
                key={exercise.id}
                onClick={() => setSelectedExercise(exercise)}
                className={`w-full p-4 rounded-lg text-left transition-all ${
                  selectedExercise?.id === exercise.id
                    ? 'bg-notez-accent/20 border border-notez-accent'
                    : 'bg-notez-card border border-notez-border hover:border-gray-500'
                }`}
              >
                <div className="flex items-start justify-between">
                  <div>
                    <h3 className="font-medium text-white">{exercise.title}</h3>
                    <p className="text-sm text-gray-500 mt-1">{exercise.description}</p>
                  </div>
                  {bestScore !== null && (
                    <div className="text-right">
                      <div className="text-notez-accent font-bold">
                        {(bestScore * 100).toFixed(0)}%
                      </div>
                      <div className="text-xs text-gray-500">Best</div>
                    </div>
                  )}
                </div>
                <div className="flex gap-2 mt-3">
                  <span className={`text-xs px-2 py-0.5 rounded ${getDifficultyColor(exercise.difficulty)}`}>
                    {exercise.difficulty}
                  </span>
                  <span className="text-xs px-2 py-0.5 rounded bg-notez-border text-gray-400">
                    {exercise.targets.length} notes
                  </span>
                  <span className="text-xs px-2 py-0.5 rounded bg-notez-border text-gray-400">
                    {exercise.bpm} BPM
                  </span>
                </div>
              </button>
            );
          })}
        </div>
      </div>

      {/* Exercise detail / player */}
      <div className="flex-1 p-6">
        {selectedExercise ? (
          <ExercisePlayer exercise={selectedExercise} />
        ) : (
          <div className="h-full flex items-center justify-center text-gray-500">
            Select an exercise to begin
          </div>
        )}
      </div>
    </div>
  );
}

function getDifficultyColor(difficulty: string) {
  switch (difficulty) {
    case 'beginner':
      return 'bg-green-500/20 text-green-400';
    case 'intermediate':
      return 'bg-yellow-500/20 text-yellow-400';
    case 'advanced':
      return 'bg-red-500/20 text-red-400';
    default:
      return 'bg-gray-500/20 text-gray-400';
  }
}

interface ExercisePlayerProps {
  exercise: typeof SAMPLE_EXERCISES[0];
}

function ExercisePlayer({ exercise }: ExercisePlayerProps) {
  const { isConnected, status, currentPitch, startListening, stopListening } = useAudioStore();
  const {
    loadExercise,
    startExercise,
    stopExercise,
    isPlaying,
    currentTargetIndex,
    currentResults,
    recordNoteResult,
    advanceTarget,
  } = useExerciseStore();

  const isListening = status?.is_running ?? false;

  const handleStart = () => {
    loadExercise(exercise);
    if (!isListening) {
      startListening();
    }
    startExercise();
  };

  const handleStop = () => {
    stopExercise();
  };

  const currentTarget = isPlaying ? exercise.targets[currentTargetIndex] : null;

  // Check if current pitch matches target
  const isNoteMatch = currentPitch?.is_valid && currentTarget &&
    currentPitch.note_name === currentTarget.note_name &&
    currentPitch.octave === currentTarget.octave;

  const isPitchGood = isNoteMatch &&
    Math.abs(currentPitch.cents_offset) <= currentTarget.pitch_tolerance_cents;

  return (
    <div className="h-full flex flex-col">
      {/* Exercise header */}
      <div className="mb-6">
        <h2 className="text-2xl font-bold">{exercise.title}</h2>
        <p className="text-gray-400">{exercise.description}</p>
      </div>

      {/* Main practice area */}
      <div className="flex-1 flex flex-col items-center justify-center">
        {isPlaying ? (
          <>
            {/* Current target */}
            <div className="text-center mb-8">
              <div className="text-gray-400 mb-2">Play this note:</div>
              <div className="text-8xl font-bold text-white note-display">
                {currentTarget?.note_name}
                <span className="text-4xl text-gray-400">{currentTarget?.octave}</span>
              </div>
              {currentTarget?.hint && (
                <div className="text-gray-500 mt-2">{currentTarget.hint}</div>
              )}
            </div>

            {/* Feedback */}
            <div className={`text-2xl font-semibold mb-8 ${
              isPitchGood ? 'text-notez-accent' :
              isNoteMatch ? 'text-notez-warning' :
              currentPitch?.is_valid ? 'text-notez-error' : 'text-gray-600'
            }`}>
              {!currentPitch?.is_valid ? 'Waiting for note...' :
               isPitchGood ? 'Perfect!' :
               isNoteMatch ? `${currentPitch.note_name} - Adjust pitch` :
               `Playing: ${currentPitch.note_name}${currentPitch.octave}`}
            </div>

            {/* Progress */}
            <div className="flex gap-2 mb-8">
              {exercise.targets.map((_, i) => (
                <div
                  key={i}
                  className={`w-4 h-4 rounded-full ${
                    i < currentTargetIndex ? 'bg-notez-accent' :
                    i === currentTargetIndex ? 'bg-white' :
                    'bg-gray-700'
                  }`}
                />
              ))}
            </div>

            {/* Manual advance (for testing) */}
            <div className="flex gap-4">
              <button
                onClick={advanceTarget}
                className="btn btn-secondary"
              >
                Next Note
              </button>
              <button
                onClick={handleStop}
                className="btn bg-notez-error"
              >
                Stop
              </button>
            </div>
          </>
        ) : (
          <>
            {/* Exercise preview */}
            <div className="text-center mb-8">
              <div className="text-gray-400 mb-4">Notes in this exercise:</div>
              <div className="flex gap-4 flex-wrap justify-center">
                {exercise.targets.map((target, i) => (
                  <div
                    key={i}
                    className="w-16 h-16 rounded-lg bg-notez-card border border-notez-border
                             flex items-center justify-center note-display"
                  >
                    <span className="text-xl">{target.note_name}</span>
                    <span className="text-sm text-gray-500">{target.octave}</span>
                  </div>
                ))}
              </div>
            </div>

            <button
              onClick={handleStart}
              disabled={!isConnected}
              className={`btn btn-primary text-lg px-8 py-3 ${
                !isConnected ? 'opacity-50 cursor-not-allowed' : ''
              }`}
            >
              Start Exercise
            </button>
          </>
        )}
      </div>

      {/* Exercise info */}
      <div className="border-t border-notez-border pt-4 flex justify-between text-sm text-gray-500">
        <span>Tempo: {exercise.bpm} BPM</span>
        <span>Notes: {exercise.targets.length}</span>
        <span>Mode: {exercise.mode}</span>
      </div>
    </div>
  );
}

export default Exercises;
