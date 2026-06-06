import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js';
import { Line, Doughnut, Bar } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale, LinearScale, PointElement, LineElement,
  BarElement, ArcElement, Title, Tooltip, Legend, Filler
);

const chartDefaults = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { labels: { color: '#9ca3af' } },
  },
  scales: {
    x: { ticks: { color: '#9ca3af' }, grid: { color: '#1a2540' } },
    y: { ticks: { color: '#9ca3af' }, grid: { color: '#1a2540' } },
  },
};

export function DailyTrendChart({ data }) {
  const chartData = {
    labels: data?.map((d) => d.date) || [],
    datasets: [{
      label: 'Daily Scans',
      data: data?.map((d) => d.scans) || [],
      borderColor: '#3b82f6',
      backgroundColor: 'rgba(59, 130, 246, 0.1)',
      fill: true,
      tension: 0.4,
    }],
  };

  return (
    <div className="h-64">
      <Line data={chartData} options={{ ...chartDefaults, plugins: { ...chartDefaults.plugins, legend: { display: false } } }} />
    </div>
  );
}

export function ThreatDistributionChart({ data }) {
  const chartData = {
    labels: ['Safe', 'Suspicious', 'Phishing'],
    datasets: [{
      data: [data?.Safe || 0, data?.Suspicious || 0, data?.Phishing || 0],
      backgroundColor: ['#10b981', '#f59e0b', '#ef4444'],
      borderColor: ['#059669', '#d97706', '#dc2626'],
      borderWidth: 2,
    }],
  };

  return (
    <div className="h-64 flex items-center justify-center">
      <Doughnut
        data={chartData}
        options={{
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { position: 'bottom', labels: { color: '#9ca3af', padding: 20 } } },
        }}
      />
    </div>
  );
}

export function ActivityBarChart({ scans, logins }) {
  const chartData = {
    labels: ['Scans', 'Logins', 'Alerts'],
    datasets: [{
      label: 'Activity Count',
      data: [scans || 0, logins || 0, 0],
      backgroundColor: ['#3b82f6', '#06b6d4', '#f59e0b'],
      borderRadius: 8,
    }],
  };

  return (
    <div className="h-48">
      <Bar data={chartData} options={{ ...chartDefaults, plugins: { ...chartDefaults.plugins, legend: { display: false } } }} />
    </div>
  );
}
