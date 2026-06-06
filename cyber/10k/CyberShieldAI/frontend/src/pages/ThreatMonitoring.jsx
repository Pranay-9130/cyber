import { useEffect, useState } from 'react';
import Layout from '../components/Layout';
import StatCard from '../components/StatCard';
import { DailyTrendChart, ThreatDistributionChart, ActivityBarChart } from '../components/Charts';
import { PredictionBadge, StatusBadge } from '../components/Badge';
import { dashboardAPI } from '../services/api';

export default function ThreatMonitoring() {
  const [stats, setStats] = useState(null);
  const [charts, setCharts] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([dashboardAPI.stats(), dashboardAPI.charts()])
      .then(([statsRes, chartsRes]) => {
        setStats(statsRes.data);
        setCharts(chartsRes.data);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <Layout title="Threat Monitoring">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-10 w-10 border-t-2 border-cyber-500"></div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout title="Threat Monitoring">
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatCard title="Total Scans" value={stats?.total_scans} icon="🔍" color="blue" />
        <StatCard title="Active Alerts" value={stats?.active_alerts} icon="🔔" color="red" />
        <StatCard title="Today's Logins" value={stats?.today_logins} icon="👤" color="cyan" />
        <StatCard title="Phishing Detected" value={stats?.phishing_urls} icon="🚨" color="yellow" />
      </div>

      <div className="grid lg:grid-cols-3 gap-6 mb-8">
        <div className="card lg:col-span-2">
          <h3 className="text-lg font-semibold text-white mb-4">Daily Scan Trend (7 Days)</h3>
          <DailyTrendChart data={charts?.daily_trend} />
        </div>
        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4">Threat Distribution</h3>
          <ThreatDistributionChart data={charts?.threat_distribution} />
        </div>
      </div>

      <div className="grid lg:grid-cols-3 gap-6 mb-8">
        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4">User Activity</h3>
          <ActivityBarChart scans={stats?.total_scans} logins={stats?.today_logins} />
        </div>

        <div className="card lg:col-span-2">
          <h3 className="text-lg font-semibold text-white mb-4">Latest Scans</h3>
          <div className="space-y-2 max-h-48 overflow-y-auto">
            {charts?.recent_scans?.map((scan) => (
              <div key={scan.id} className="flex items-center justify-between py-2 px-3 bg-cyber-900 rounded-lg">
                <p className="text-sm font-mono text-gray-300 truncate flex-1 mr-3">
                  {scan.scan_type === 'url'
                    ? scan.url
                    : `${scan.scan_type.toUpperCase()}: ${scan.content?.slice(0, 80) || ''}${scan.content?.length > 80 ? '...' : ''}`}
                </p>
                <PredictionBadge prediction={scan.prediction} />
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="card">
        <h3 className="text-lg font-semibold text-white mb-4">Login Activities</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-gray-400 border-b border-cyber-700">
                <th className="text-left py-3 px-2">IP Address</th>
                <th className="text-left py-3 px-2">Status</th>
                <th className="text-left py-3 px-2">Time</th>
              </tr>
            </thead>
            <tbody>
              {charts?.recent_logins?.length ? charts.recent_logins.map((log) => (
                <tr key={log.id} className="border-b border-cyber-700/50">
                  <td className="py-3 px-2 font-mono text-gray-300">{log.ip_address}</td>
                  <td className="py-3 px-2"><StatusBadge status={log.status} /></td>
                  <td className="py-3 px-2 text-gray-500">{new Date(log.login_time).toLocaleString()}</td>
                </tr>
              )) : (
                <tr><td colSpan={3} className="py-6 text-center text-gray-500">No login activity recorded.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </Layout>
  );
}
