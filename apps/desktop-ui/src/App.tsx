import { Routes, Route } from 'react-router-dom';
import { useEffect } from 'react';
import { useAudioStore } from './store/audioStore';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import Practice from './pages/Practice';
import Exercises from './pages/Exercises';
import Settings from './pages/Settings';

function App() {
  const { connect, disconnect } = useAudioStore();

  useEffect(() => {
    // Connect to audio engine on mount
    connect();

    return () => {
      disconnect();
    };
  }, [connect, disconnect]);

  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/practice" element={<Practice />} />
        <Route path="/exercises" element={<Exercises />} />
        <Route path="/settings" element={<Settings />} />
      </Routes>
    </Layout>
  );
}

export default App;
