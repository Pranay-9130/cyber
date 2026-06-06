import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import Landing from './pages/Landing';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import URLScanner from './pages/URLScanner';
import EmailScanner from './pages/EmailScanner';
import MessageScanner from './pages/MessageScanner';
import ThreatMonitoring from './pages/ThreatMonitoring';
import Alerts from './pages/Alerts';
import Reports from './pages/Reports';
import AdminDashboard from './pages/AdminDashboard';

export default function App() {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-cyber-900">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-cyber-500"></div>
      </div>
    );
  }

  return (
    <Routes>
      <Route path="/" element={user ? <Navigate to="/dashboard" /> : <Landing />} />
      <Route path="/login" element={user ? <Navigate to="/dashboard" /> : <Login />} />
      <Route path="/register" element={user ? <Navigate to="/dashboard" /> : <Register />} />
      <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
      <Route path="/scanner" element={<ProtectedRoute><URLScanner /></ProtectedRoute>} />
      <Route path="/scanner/email" element={<ProtectedRoute><EmailScanner /></ProtectedRoute>} />
      <Route path="/scanner/message" element={<ProtectedRoute><MessageScanner /></ProtectedRoute>} />
      <Route path="/monitoring" element={<ProtectedRoute><ThreatMonitoring /></ProtectedRoute>} />
      <Route path="/alerts" element={<ProtectedRoute><Alerts /></ProtectedRoute>} />
      <Route path="/reports" element={<ProtectedRoute><Reports /></ProtectedRoute>} />
      <Route path="/admin" element={<ProtectedRoute adminOnly><AdminDashboard /></ProtectedRoute>} />
      <Route path="*" element={<Navigate to="/" />} />
    </Routes>
  );
}
