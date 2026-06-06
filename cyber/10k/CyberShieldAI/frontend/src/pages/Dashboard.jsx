import { useEffect, useState } from 'react';
import Layout from '../components/Layout';
import StatCard from '../components/StatCard';
import { DailyTrendChart, ThreatDistributionChart } from '../components/Charts';
import { PredictionBadge, SeverityBadge } from '../components/Badge';
import { dashboardAPI } from '../services/api';
import { Link } from 'react-router-dom';

export default function Dashboard() {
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
      <Layout title="Dashboard">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-10 w-10 border-t-2 border-cyber-500"></div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout title="Dashboard">
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatCard title="Total Scans" value={stats?.total_scans} icon="🔍" color="blue" />
        <StatCard title="Safe URLs" value={stats?.safe_urls} icon="✅" color="green" />
        <StatCard title="Suspicious" value={stats?.suspicious_urls} icon="⚠️" color="yellow" />
        <StatCard title="Phishing" value={stats?.phishing_urls} icon="🚨" color="red" />
      </div>

      <div className="grid lg:grid-cols-2 gap-6 mb-8">
        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4">Daily Scan Trend</h3>
          <DailyTrendChart data={charts?.daily_trend} />
        </div>
        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4">Threat Distribution</h3>
          <ThreatDistributionChart data={charts?.threat_distribution} />
        </div>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-white">Recent Scans</h3>
            <Link to="/scanner" className="text-sm text-cyber-400 hover:text-cyber-300">View all →</Link>
          </div>
          <div className="space-y-3">
            {charts?.recent_scans?.length ? charts.recent_scans.map((scan) => (
              <div key={scan.id} className="flex items-center justify-between py-2 border-b border-cyber-700 last:border-0">
                <div className="flex-1 min-w-0 mr-4">
                  <p className="text-sm text-gray-300 truncate font-mono">{scan.url}</p>
                  <p className="text-xs text-gray-500">{new Date(scan.created_at).toLocaleString()}</p>
                </div>
                <PredictionBadge prediction={scan.prediction} />
              </div>
            )) : (
              <p className="text-gray-500 text-sm">No scans yet. <Link to="/scanner" className="text-cyber-400">Scan a URL</Link></p>
            )}
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-white">Recent Alerts</h3>
            <Link to="/alerts" className="text-sm text-cyber-400 hover:text-cyber-300">View all →</Link>
          </div>
          <div className="space-y-3">
            {charts?.recent_alerts?.length ? charts.recent_alerts.map((alert) => (
              <div key={alert.id} className="py-2 border-b border-cyber-700 last:border-0">
                <div className="flex items-center justify-between mb-1">
                  <p className="text-sm font-medium text-white">{alert.title}</p>
                  <SeverityBadge severity={alert.severity} />
                </div>
                <p className="text-xs text-gray-500">{new Date(alert.created_at).toLocaleString()}</p>
              </div>
            )) : (
              <p className="text-gray-500 text-sm">No active alerts.</p>
            )}
          </div>
        </div>
      </div>
    </Layout>
  );
}
