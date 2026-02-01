import { ReactNode } from 'react';
import { NavLink } from 'react-router-dom';
import { useAudioStore } from '../store/audioStore';

interface LayoutProps {
  children: ReactNode;
}

function Layout({ children }: LayoutProps) {
  const { isConnected, status } = useAudioStore();

  return (
    <div className="h-full flex flex-col bg-notez-bg">
      {/* Header */}
      <header className="flex items-center justify-between px-6 py-3 border-b border-notez-border">
        <div className="flex items-center gap-8">
          <h1 className="text-xl font-bold text-notez-accent">NotEz</h1>
          <nav className="flex gap-1">
            <NavItem to="/" label="Dashboard" />
            <NavItem to="/practice" label="Practice" />
            <NavItem to="/exercises" label="Exercises" />
            <NavItem to="/settings" label="Settings" />
          </nav>
        </div>

        <div className="flex items-center gap-4">
          {/* Connection status */}
          <div className="flex items-center gap-2 text-sm">
            <div
              className={`w-2 h-2 rounded-full ${
                isConnected ? 'bg-notez-accent' : 'bg-notez-error'
              }`}
            />
            <span className="text-gray-400">
              {isConnected ? 'Connected' : 'Disconnected'}
            </span>
          </div>

          {/* Engine status */}
          {status && (
            <div className="text-sm text-gray-500">
              {status.is_running ? (
                <span className="text-notez-accent">Listening</span>
              ) : (
                <span>Idle</span>
              )}
              {status.mock_mode && (
                <span className="ml-2 text-yellow-500">(Debug)</span>
              )}
            </div>
          )}
        </div>
      </header>

      {/* Main content */}
      <main className="flex-1 overflow-auto">
        {children}
      </main>
    </div>
  );
}

interface NavItemProps {
  to: string;
  label: string;
}

function NavItem({ to, label }: NavItemProps) {
  return (
    <NavLink
      to={to}
      className={({ isActive }) =>
        `px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
          isActive
            ? 'bg-notez-card text-white'
            : 'text-gray-400 hover:text-white hover:bg-notez-card/50'
        }`
      }
    >
      {label}
    </NavLink>
  );
}

export default Layout;
