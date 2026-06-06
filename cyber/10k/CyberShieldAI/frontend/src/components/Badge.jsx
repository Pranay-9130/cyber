export function PredictionBadge({ prediction }) {
  const classes = {
    Safe: 'badge-safe',
    Suspicious: 'badge-suspicious',
    Phishing: 'badge-phishing',
  };
  return <span className={classes[prediction] || 'badge'}>{prediction}</span>;
}

export function SeverityBadge({ severity }) {
  const classes = {
    Low: 'badge-low',
    Medium: 'badge-medium',
    High: 'badge-high',
    Critical: 'badge-critical',
  };
  return <span className={classes[severity] || 'badge'}>{severity}</span>;
}

export function StatusBadge({ status }) {
  const colors = {
    active: 'bg-red-900/50 text-red-400 border-red-700',
    acknowledged: 'bg-yellow-900/50 text-yellow-400 border-yellow-700',
    resolved: 'bg-green-900/50 text-green-400 border-green-700',
    success: 'bg-green-900/50 text-green-400 border-green-700',
    failed: 'bg-red-900/50 text-red-400 border-red-700',
    blocked: 'bg-orange-900/50 text-orange-400 border-orange-700',
  };
  return (
    <span className={`badge ${colors[status] || ''} border capitalize`}>{status}</span>
  );
}
