import { useEffect, useState } from 'react';
import Layout from '../components/Layout';
import StatCard from '../components/StatCard';
import { PredictionBadge, SeverityBadge, StatusBadge } from '../components/Badge';
import { adminAPI } from '../services/api';

export default function AdminDashboard() {
  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState([]);
  const [scans, setScans] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [tab, setTab] = useState('overview');
  const [loading, setLoading] = useState(true);

  const loadData = () => {
    Promise.all([
      adminAPI.stats(),
      adminAPI.users(),
      adminAPI.scans(),
      adminAPI.alerts(),
    ])
      .then(([statsRes, usersRes, scansRes, alertsRes]) => {
        setStats(statsRes.data);
        setUsers(usersRes.data.users);
        setScans(scansRes.data.scans);
        setAlerts(alertsRes.data.alerts);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  useEffect(() => { loadData(); }, []);

  const handleDeleteUser = async (id) => {
    if (!window.confirm('Are you sure you want to delete this user?')) return;
    try {
      await adminAPI.deleteUser(id);
      loadData();
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to delete user.');
    }
  };

  const handleBlockUser = async (id, blocked) => {
    try {
      await adminAPI.blockUser(id, blocked);
      loadData();
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to update user.');
    }
  };

  if (loading) {
    return (
      <Layout title="Admin Panel">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-10 w-10 border-t-2 border-cyber-500"></div>
        </div>
      </Layout>
    );
  }

  const tabs = [
    { id: 'overview', label: 'Overview' },
    { id: 'users', label: 'Users' },
    { id: 'scans', label: 'All Scans' },
    { id: 'alerts', label: 'Alerts' },
  ];

  return (
    <Layout title="Admin Panel">
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatCard title="Total Users" value={stats?.total_users} icon="👥" color="blue" />
        <StatCard title="Total Scans" value={stats?.total_scans} icon="🔍" color="cyan" />
        <StatCard title="Active Threats" value={stats?.active_threats} icon="🚨" color="red" />
        <StatCard title="Today's Logins" value={stats?.today_logins} icon="📊" color="green" />
      </div>

      <div className="flex gap-2 mb-6 border-b border-cyber-700 pb-px">
        {tabs.map((t) => (
          <button
            key={t.id}
            onClick={() => setTab(t.id)}
            className={`px-4 py-2.5 text-sm font-medium rounded-t-lg transition-all ${
              tab === t.id
                ? 'bg-cyber-700 text-white border-b-2 border-cyber-500'
                : 'text-gray-400 hover:text-white'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {tab === 'overview' && (
        <div className="grid md:grid-cols-2 gap-6">
          <div className="card">
            <h3 className="font-semibold text-white mb-4">System Overview</h3>
            <div className="space-y-3">
              <div className="flex justify-between py-2 border-b border-cyber-700">
                <span className="text-gray-400">Phishing Scans</span>
                <span className="text-red-400 font-medium">{stats?.phishing_scans}</span>
              </div>
              <div className="flex justify-between py-2 border-b border-cyber-700">
                <span className="text-gray-400">Blocked Users</span>
                <span className="text-orange-400 font-medium">{stats?.blocked_users}</span>
              </div>
              <div className="flex justify-between py-2">
                <span className="text-gray-400">Active Alerts</span>
                <span className="text-yellow-400 font-medium">{stats?.active_threats}</span>
              </div>
            </div>
          </div>
          <div className="card">
            <h3 className="font-semibold text-white mb-4">Recent Alerts</h3>
            {alerts.slice(0, 5).map((alert) => (
              <div key={alert.id} className="py-2 border-b border-cyber-700 last:border-0">
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-sm text-white">{alert.title}</span>
                  <SeverityBadge severity={alert.severity} />
                </div>
                <p className="text-xs text-gray-500">{alert.user_name} · {new Date(alert.created_at).toLocaleString()}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'users' && (
        <div className="card overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-gray-400 border-b border-cyber-700">
                <th className="text-left py-3 px-2">Name</th>
                <th className="text-left py-3 px-2">Email</th>
                <th className="text-left py-3 px-2">Role</th>
                <th className="text-left py-3 px-2">Status</th>
                <th className="text-left py-3 px-2">Actions</th>
              </tr>
            </thead>
            <tbody>
              {users.map((user) => (
                <tr key={user.id} className="border-b border-cyber-700/50">
                  <td className="py-3 px-2 text-white">{user.name}</td>
                  <td className="py-3 px-2 text-gray-300">{user.email}</td>
                  <td className="py-3 px-2 capitalize text-gray-300">{user.role}</td>
                  <td className="py-3 px-2">
                    {user.is_blocked ? (
                      <span className="badge-phishing">Blocked</span>
                    ) : (
                      <span className="badge-safe">Active</span>
                    )}
                  </td>
                  <td className="py-3 px-2">
                    <div className="flex gap-2">
                      <button
                        onClick={() => handleBlockUser(user.id, !user.is_blocked)}
                        className="btn-secondary text-xs py-1 px-2"
                      >
                        {user.is_blocked ? 'Unblock' : 'Block'}
                      </button>
                      {user.role !== 'admin' && (
                        <button
                          onClick={() => handleDeleteUser(user.id)}
                          className="btn-danger text-xs py-1 px-2"
                        >
                          Delete
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === 'scans' && (
        <div className="card overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-gray-400 border-b border-cyber-700">
                <th className="text-left py-3 px-2">User</th>
                <th className="text-left py-3 px-2">URL</th>
                <th className="text-left py-3 px-2">Prediction</th>
                <th className="text-left py-3 px-2">Risk</th>
                <th className="text-left py-3 px-2">Date</th>
              </tr>
            </thead>
            <tbody>
              {scans.map((scan) => (
                <tr key={scan.id} className="border-b border-cyber-700/50">
                  <td className="py-3 px-2 text-gray-300">{scan.user_name}</td>
                  <td className="py-3 px-2 font-mono text-gray-300 max-w-xs truncate">{scan.url}</td>
                  <td className="py-3 px-2"><PredictionBadge prediction={scan.prediction} /></td>
                  <td className="py-3 px-2 text-gray-300">{(scan.risk_score * 100).toFixed(1)}%</td>
                  <td className="py-3 px-2 text-gray-500">{new Date(scan.created_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === 'alerts' && (
        <div className="space-y-4">
          {alerts.map((alert) => (
            <div key={alert.id} className="card">
              <div className="flex items-center gap-3 mb-2">
                <h3 className="font-semibold text-white">{alert.title}</h3>
                <SeverityBadge severity={alert.severity} />
                <StatusBadge status={alert.status} />
              </div>
              <p className="text-sm text-gray-400 mb-1">{alert.message}</p>
              <p className="text-xs text-gray-600">{alert.user_name} · {new Date(alert.created_at).toLocaleString()}</p>
            </div>
          ))}
        </div>
      )}
    </Layout>
  );
}
