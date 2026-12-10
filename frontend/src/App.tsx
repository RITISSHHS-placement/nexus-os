import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuthStore } from './store/auth';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import Missions from './pages/Missions';
import MissionDetail from './pages/MissionDetail';
import Agents from './pages/Agents';
import Repositories from './pages/Repositories';
import Security from './pages/Security';
import Deployments from './pages/Deployments';
import Incidents from './pages/Incidents';
import Settings from './pages/Settings';
import AnalysisReport from './pages/AnalysisReport';
import Login from './pages/Login';

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const token = useAuthStore(s => s.token);
  if (!token) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/" element={<ProtectedRoute><Layout /></ProtectedRoute>}>
        <Route index element={<Dashboard />} />
        <Route path="missions" element={<Missions />} />
        <Route path="missions/:id" element={<MissionDetail />} />
        <Route path="agents" element={<Agents />} />
        <Route path="repositories" element={<Repositories />} />
        <Route path="security" element={<Security />} />
        <Route path="deployments" element={<Deployments />} />
        <Route path="incidents" element={<Incidents />} />
        <Route path="settings" element={<Settings />} />
        <Route path="missions/:id/analysis" element={<AnalysisReport />} />
      </Route>
    </Routes>
  );
}
