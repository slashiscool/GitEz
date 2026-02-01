import { useNavigate } from 'react-router-dom';
import { useAudioStore } from '../store/audioStore';
import { useExerciseStore } from '../store/exerciseStore';

function Dashboard() {
  const navigate = useNavigate();
  const { isConnected, status } = useAudioStore();
  const { totalPracticeTime, sessions, exerciseHistory } = useExerciseStore();

  // Calculate stats
  const totalSessions = sessions.length;
  const recentSessions = sessions.slice(-5);

  // Calculate average accuracy from exercise history
  const allResults = Object.values(exerciseHistory).flat();
  const avgPitchAccuracy = allResults.length > 0
    ? allResults.reduce((sum, r) => sum + r.pitchAccuracy, 0) / allResults.length
    : 0;
  const avgTimingAccuracy = allResults.length > 0
    ? allResults.reduce((sum, r) => sum + r.timingAccuracy, 0) / allResults.length
    : 0;

  return (
    <div className="p-6 space-y-6">
      {/* Welcome header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white">Welcome to NotEz</h1>
          <p className="text-gray-400 mt-1">Your guitar learning companion</p>
        </div>

        {/* Quick start button */}
        <button
          onClick={() => navigate('/practice')}
          className="btn btn-primary text-lg px-8 py-3"
          disabled={!isConnected}
        >
          Start Practice
        </button>
      </div>

      {/* Status cards */}
      <div className="grid grid-cols-4 gap-4">
        <StatCard
          label="Practice Time"
          value={`${totalPracticeTime.toFixed(0)} min`}
          color="accent"
        />
        <StatCard
          label="Sessions"
          value={totalSessions.toString()}
          color="blue"
        />
        <StatCard
          label="Pitch Accuracy"
          value={`${(avgPitchAccuracy * 100).toFixed(0)}%`}
          color="green"
        />
        <StatCard
          label="Timing Accuracy"
          value={`${(avgTimingAccuracy * 100).toFixed(0)}%`}
          color="yellow"
        />
      </div>

      {/* Main content grid */}
      <div className="grid grid-cols-3 gap-6">
        {/* Quick actions */}
        <div className="card col-span-2">
          <h2 className="text-xl font-semibold mb-4">Quick Start</h2>
          <div className="grid grid-cols-2 gap-4">
            <QuickAction
              title="Note Trainer"
              description="Practice identifying and playing single notes"
              onClick={() => navigate('/practice')}
              icon="N"
            />
            <QuickAction
              title="Open Strings"
              description="Learn the six open strings"
              onClick={() => navigate('/exercises')}
              icon="O"
            />
            <QuickAction
              title="Tuner Mode"
              description="Tune your guitar with visual feedback"
              onClick={() => navigate('/practice')}
              icon="T"
            />
            <QuickAction
              title="Scale Practice"
              description="Practice scales with timing"
              onClick={() => navigate('/exercises')}
              icon="S"
            />
          </div>
        </div>

        {/* Connection status */}
        <div className="card">
          <h2 className="text-xl font-semibold mb-4">System Status</h2>
          <div className="space-y-3">
            <StatusItem
              label="Audio Engine"
              status={isConnected ? 'connected' : 'disconnected'}
            />
            <StatusItem
              label="Listening"
              status={status?.is_running ? 'active' : 'inactive'}
            />
            <StatusItem
              label="Mode"
              status={status?.mock_mode ? 'debug' : 'production'}
            />
            {status && (
              <div className="text-sm text-gray-500 mt-4">
                <div>Sample Rate: {status.sample_rate} Hz</div>
                <div>Buffer Size: {status.buffer_size}</div>
                <div>Latency: {status.latency_ms.toFixed(1)} ms</div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Recent activity */}
      {recentSessions.length > 0 && (
        <div className="card">
          <h2 className="text-xl font-semibold mb-4">Recent Sessions</h2>
          <div className="space-y-2">
            {recentSessions.reverse().map((session) => (
              <div
                key={session.id}
                className="flex items-center justify-between p-3 bg-notez-bg rounded-lg"
              >
                <div>
                  <div className="text-white">
                    {new Date(session.startTime).toLocaleDateString()}
                  </div>
                  <div className="text-sm text-gray-500">
                    {session.exerciseResults.length} exercises completed
                  </div>
                </div>
                <div className="text-gray-400">
                  {session.endTime
                    ? `${((session.endTime - session.startTime) / 60000).toFixed(0)} min`
                    : 'In progress'}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Getting started guide for new users */}
      {totalSessions === 0 && (
        <div className="card bg-notez-accent/10 border-notez-accent">
          <h2 className="text-xl font-semibold mb-4 text-notez-accent">
            Getting Started
          </h2>
          <ol className="space-y-3 text-gray-300">
            <li className="flex gap-3">
              <span className="flex-shrink-0 w-6 h-6 rounded-full bg-notez-accent text-black
                             flex items-center justify-center text-sm font-bold">
                1
              </span>
              <span>Connect your guitar to a microphone or audio interface</span>
            </li>
            <li className="flex gap-3">
              <span className="flex-shrink-0 w-6 h-6 rounded-full bg-notez-accent text-black
                             flex items-center justify-center text-sm font-bold">
                2
              </span>
              <span>Go to Settings and select your audio input device</span>
            </li>
            <li className="flex gap-3">
              <span className="flex-shrink-0 w-6 h-6 rounded-full bg-notez-accent text-black
                             flex items-center justify-center text-sm font-bold">
                3
              </span>
              <span>Click "Start Practice" to begin detecting notes</span>
            </li>
            <li className="flex gap-3">
              <span className="flex-shrink-0 w-6 h-6 rounded-full bg-notez-accent text-black
                             flex items-center justify-center text-sm font-bold">
                4
              </span>
              <span>Try the exercises to practice specific skills</span>
            </li>
          </ol>
        </div>
      )}
    </div>
  );
}

interface StatCardProps {
  label: string;
  value: string;
  color: 'accent' | 'blue' | 'green' | 'yellow';
}

function StatCard({ label, value, color }: StatCardProps) {
  const colorClasses = {
    accent: 'text-notez-accent',
    blue: 'text-blue-400',
    green: 'text-green-400',
    yellow: 'text-yellow-400',
  };

  return (
    <div className="card">
      <div className="text-sm text-gray-500">{label}</div>
      <div className={`text-2xl font-bold ${colorClasses[color]}`}>{value}</div>
    </div>
  );
}

interface QuickActionProps {
  title: string;
  description: string;
  onClick: () => void;
  icon: string;
}

function QuickAction({ title, description, onClick, icon }: QuickActionProps) {
  return (
    <button
      onClick={onClick}
      className="p-4 bg-notez-bg rounded-lg border border-notez-border
                 hover:border-notez-accent transition-all text-left group"
    >
      <div className="flex items-start gap-3">
        <div className="w-10 h-10 rounded-lg bg-notez-accent/20 flex items-center justify-center
                       text-notez-accent font-bold group-hover:bg-notez-accent group-hover:text-black
                       transition-all">
          {icon}
        </div>
        <div>
          <div className="font-medium text-white">{title}</div>
          <div className="text-sm text-gray-500">{description}</div>
        </div>
      </div>
    </button>
  );
}

interface StatusItemProps {
  label: string;
  status: 'connected' | 'disconnected' | 'active' | 'inactive' | 'debug' | 'production';
}

function StatusItem({ label, status }: StatusItemProps) {
  const statusConfig = {
    connected: { color: 'bg-notez-accent', text: 'Connected' },
    disconnected: { color: 'bg-notez-error', text: 'Disconnected' },
    active: { color: 'bg-notez-accent', text: 'Active' },
    inactive: { color: 'bg-gray-600', text: 'Inactive' },
    debug: { color: 'bg-yellow-500', text: 'Debug' },
    production: { color: 'bg-notez-accent', text: 'Production' },
  };

  const config = statusConfig[status];

  return (
    <div className="flex items-center justify-between">
      <span className="text-gray-400">{label}</span>
      <div className="flex items-center gap-2">
        <div className={`w-2 h-2 rounded-full ${config.color}`} />
        <span className="text-white text-sm">{config.text}</span>
      </div>
    </div>
  );
}

export default Dashboard;
