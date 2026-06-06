import { useEffect, useState } from 'react';
import Layout from '../components/Layout';
import { SeverityBadge, StatusBadge } from '../components/Badge';
import { alertsAPI } from '../services/api';

export default function Alerts() {
  const [alerts, setAlerts] = useState([]);
  const [filter, setFilter] = useState('all');
  const [loading, setLoading] = useState(true);

  const loadAlerts = () => {
    setLoading(true);
    const params = {};
    if (filter !== 'all') params.status = filter;
    alertsAPI.getAll(params)
      .then((res) => setAlerts(res.data.alerts))
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  useEffect(() => { loadAlerts(); }, [filter]);

  const handleUpdateStatus = async (id, status) => {
    try {
      await alertsAPI.update(id, { status });
      loadAlerts();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <Layout title="Security Alerts">
      <div className="flex items-center gap-3 mb-6">
        {['all', 'active', 'acknowledged', 'resolved'].map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`px-4 py-2 rounded-lg text-sm font-medium capitalize transition-all ${
              filter === f
                ? 'bg-cyber-500 text-white'
                : 'bg-cyber-800 text-gray-400 hover:text-white border border-cyber-700'
            }`}
          >
            {f}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-10 w-10 border-t-2 border-cyber-500"></div>
        </div>
      ) : alerts.length === 0 ? (
        <div className="card text-center py-16">
          <span className="text-4xl mb-4 block">✅</span>
          <p className="text-gray-400">No alerts found. Your systems are secure.</p>
        </div>
      ) : (
        <div className="space-y-4">
          {alerts.map((alert) => (
            <div key={alert.id} className="card hover:border-cyber-500/30 transition-all">
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <h3 className="font-semibold text-white">{alert.title}</h3>
                    <SeverityBadge severity={alert.severity} />
                    <StatusBadge status={alert.status} />
                  </div>
                  <p className="text-gray-400 text-sm mb-2">{alert.message}</p>
                  <p className="text-xs text-gray-600">{new Date(alert.created_at).toLocaleString()}</p>
                </div>
                {alert.status === 'active' && (
                  <div className="flex gap-2">
                    <button
                      onClick={() => handleUpdateStatus(alert.id, 'acknowledged')}
                      className="btn-secondary text-xs py-1.5 px-3"
                    >
                      Acknowledge
                    </button>
                    <button
                      onClick={() => handleUpdateStatus(alert.id, 'resolved')}
                      className="btn-primary text-xs py-1.5 px-3"
                    >
                      Resolve
                    </button>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </Layout>
  );
}
