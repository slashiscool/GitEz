import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface ExerciseTarget {
  note_name: string;
  octave: number;
  duration_beats: number;
  pitch_tolerance_cents: number;
  timing_tolerance_ms: number;
  stability_required: boolean;
  hint?: string;
}

interface Exercise {
  id: string;
  title: string;
  description: string;
  mode: string;
  difficulty: string;
  bpm: number;
  time_signature: [number, number];
  targets: ExerciseTarget[];
  scoring_rules: {
    pitch_weight: number;
    timing_weight: number;
    stability_weight: number;
    pass_threshold: number;
  };
}

interface ExerciseResult {
  exerciseId: string;
  timestamp: number;
  pitchAccuracy: number;
  timingAccuracy: number;
  overallScore: number;
  notesHit: number;
  notesTotal: number;
}

interface PracticeSession {
  id: string;
  startTime: number;
  endTime: number | null;
  exerciseResults: ExerciseResult[];
}

interface ExerciseState {
  // Current exercise
  currentExercise: Exercise | null;
  currentTargetIndex: number;
  isPlaying: boolean;
  isPaused: boolean;

  // Results tracking
  currentResults: {
    notesHit: number;
    notesMissed: number;
    pitchScores: number[];
    timingScores: number[];
  };

  // History (persisted)
  sessions: PracticeSession[];
  exerciseHistory: Record<string, ExerciseResult[]>;

  // Stats
  totalPracticeTime: number;
  averagePitchAccuracy: number;
  averageTimingAccuracy: number;

  // Actions
  loadExercise: (exercise: Exercise) => void;
  startExercise: () => void;
  pauseExercise: () => void;
  resumeExercise: () => void;
  stopExercise: () => void;
  advanceTarget: () => void;
  recordNoteResult: (pitchScore: number, timingScore: number, hit: boolean) => void;
  completeExercise: () => ExerciseResult | null;
  startSession: () => void;
  endSession: () => void;
}

export const useExerciseStore = create<ExerciseState>()(
  persist(
    (set, get) => ({
      // Initial state
      currentExercise: null,
      currentTargetIndex: 0,
      isPlaying: false,
      isPaused: false,

      currentResults: {
        notesHit: 0,
        notesMissed: 0,
        pitchScores: [],
        timingScores: [],
      },

      sessions: [],
      exerciseHistory: {},
      totalPracticeTime: 0,
      averagePitchAccuracy: 0,
      averageTimingAccuracy: 0,

      // Load exercise
      loadExercise: (exercise) => {
        set({
          currentExercise: exercise,
          currentTargetIndex: 0,
          isPlaying: false,
          isPaused: false,
          currentResults: {
            notesHit: 0,
            notesMissed: 0,
            pitchScores: [],
            timingScores: [],
          },
        });
      },

      // Start exercise
      startExercise: () => {
        const { currentExercise } = get();
        if (!currentExercise) return;

        set({
          isPlaying: true,
          isPaused: false,
          currentTargetIndex: 0,
          currentResults: {
            notesHit: 0,
            notesMissed: 0,
            pitchScores: [],
            timingScores: [],
          },
        });
      },

      // Pause
      pauseExercise: () => {
        set({ isPaused: true });
      },

      // Resume
      resumeExercise: () => {
        set({ isPaused: false });
      },

      // Stop
      stopExercise: () => {
        set({
          isPlaying: false,
          isPaused: false,
          currentTargetIndex: 0,
        });
      },

      // Advance to next target
      advanceTarget: () => {
        const { currentTargetIndex, currentExercise } = get();
        if (!currentExercise) return;

        const nextIndex = currentTargetIndex + 1;
        if (nextIndex >= currentExercise.targets.length) {
          // Exercise complete
          get().completeExercise();
        } else {
          set({ currentTargetIndex: nextIndex });
        }
      },

      // Record note result
      recordNoteResult: (pitchScore, timingScore, hit) => {
        const { currentResults } = get();

        set({
          currentResults: {
            notesHit: currentResults.notesHit + (hit ? 1 : 0),
            notesMissed: currentResults.notesMissed + (hit ? 0 : 1),
            pitchScores: [...currentResults.pitchScores, pitchScore],
            timingScores: [...currentResults.timingScores, timingScore],
          },
        });
      },

      // Complete exercise and return results
      completeExercise: () => {
        const { currentExercise, currentResults, exerciseHistory } = get();
        if (!currentExercise) return null;

        const pitchAccuracy = currentResults.pitchScores.length > 0
          ? currentResults.pitchScores.reduce((a, b) => a + b, 0) / currentResults.pitchScores.length
          : 0;

        const timingAccuracy = currentResults.timingScores.length > 0
          ? currentResults.timingScores.reduce((a, b) => a + b, 0) / currentResults.timingScores.length
          : 0;

        const { scoring_rules } = currentExercise;
        const overallScore =
          pitchAccuracy * scoring_rules.pitch_weight +
          timingAccuracy * scoring_rules.timing_weight;

        const result: ExerciseResult = {
          exerciseId: currentExercise.id,
          timestamp: Date.now(),
          pitchAccuracy,
          timingAccuracy,
          overallScore,
          notesHit: currentResults.notesHit,
          notesTotal: currentExercise.targets.length,
        };

        // Update history
        const history = exerciseHistory[currentExercise.id] || [];
        history.push(result);

        set({
          isPlaying: false,
          isPaused: false,
          exerciseHistory: {
            ...exerciseHistory,
            [currentExercise.id]: history,
          },
        });

        return result;
      },

      // Start a new practice session
      startSession: () => {
        const newSession: PracticeSession = {
          id: `session-${Date.now()}`,
          startTime: Date.now(),
          endTime: null,
          exerciseResults: [],
        };

        set((state) => ({
          sessions: [...state.sessions, newSession],
        }));
      },

      // End current session
      endSession: () => {
        set((state) => {
          const sessions = [...state.sessions];
          const lastSession = sessions[sessions.length - 1];
          if (lastSession && !lastSession.endTime) {
            lastSession.endTime = Date.now();
            const duration = (lastSession.endTime - lastSession.startTime) / 1000 / 60; // minutes
            return {
              sessions,
              totalPracticeTime: state.totalPracticeTime + duration,
            };
          }
          return state;
        });
      },
    }),
    {
      name: 'notez-exercise-storage',
      partialize: (state) => ({
        sessions: state.sessions,
        exerciseHistory: state.exerciseHistory,
        totalPracticeTime: state.totalPracticeTime,
      }),
    }
  )
);
