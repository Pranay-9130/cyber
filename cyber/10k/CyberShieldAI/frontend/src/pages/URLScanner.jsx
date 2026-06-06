import { useState, useEffect } from 'react';
import Layout from '../components/Layout';
import { PredictionBadge } from '../components/Badge';
import { phishingAPI } from '../services/api';

export default function URLScanner() {
  const [url, setUrl] = useState('');
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const loadHistory = () => {
    phishingAPI.history().then((res) => setHistory(res.data.scans)).catch(console.error);
  };

  useEffect(() => { loadHistory(); }, []);

  const handleScan = async (e) => {
    e.preventDefault();
    setError('');
    setResult(null);
    setLoading(true);
    try {
      const res = await phishingAPI.check(url);
      setResult(res.data);
      loadHistory();
    } catch (err) {
      setError(err.response?.data?.error || 'Scan failed.');
    } finally {
      setLoading(false);
    }
  };

  const riskColor = (score) => {
    if (score >= 0.7) return 'text-red-400';
    if (score >= 0.4) return 'text-yellow-400';
    return 'text-green-400';
  };

  return (
    <Layout title="URL Scanner">
      <div className="max-w-4xl mx-auto">
        <div className="card mb-8">
          <h2 className="text-lg font-semibold text-white mb-2">Phishing URL Detection</h2>
          <p className="text-gray-400 text-sm mb-6">
            Enter a URL to analyze it with our ML-powered phishing detection engine.
          </p>

          <form onSubmit={handleScan} className="flex gap-3">
            <input
              type="text"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              className="input-field flex-1 font-mono"
              placeholder="https://example.com"
              required
            />
            <button type="submit" disabled={loading} className="btn-primary whitespace-nowrap">
              {loading ? 'Scanning...' : 'Scan URL'}
            </button>
          </form>

          {error && (
            <div className="mt-4 bg-red-900/30 border border-red-700 text-red-400 px-4 py-3 rounded-lg text-sm">
              {error}
            </div>
          )}
        </div>

        {result && (
          <div className="card mb-8 border-2 border-cyber-500/30">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-lg font-semibold text-white">Scan Results</h3>
              <PredictionBadge prediction={result.prediction} />
            </div>

            <div className="grid md:grid-cols-3 gap-6 mb-6">
              <div className="bg-cyber-900 rounded-lg p-4 text-center">
                <p className="text-sm text-gray-400 mb-1">Risk Score</p>
                <p className={`text-3xl font-bold ${riskColor(result.risk_score)}`}>
                  {(result.risk_score * 100).toFixed(1)}%
                </p>
              </div>
              <div className="bg-cyber-900 rounded-lg p-4 text-center">
                <p className="text-sm text-gray-400 mb-1">Threat Level</p>
                <p className="text-3xl font-bold text-white">{result.threat_level}</p>
              </div>
              <div className="bg-cyber-900 rounded-lg p-4 text-center">
                <p className="text-sm text-gray-400 mb-1">Classification</p>
                <p className="text-3xl font-bold text-white">{result.prediction}</p>
              </div>
            </div>

            <div className="bg-cyber-900 rounded-lg p-4">
              <p className="text-sm text-gray-400 mb-1">Scanned URL</p>
              <p className="font-mono text-sm text-cyber-300 break-all">{result.url}</p>
            </div>

            <div className="mt-4 bg-cyber-900/50 border border-cyber-600 rounded-lg p-4">
              <p className="text-sm font-medium text-cyber-300 mb-1">Recommendation</p>
              <p className="text-sm text-gray-300">{result.recommendation}</p>
            </div>
          </div>
        )}

        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4">Scan History</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-gray-400 border-b border-cyber-700">
                  <th className="text-left py-3 px-2">URL</th>
                  <th className="text-left py-3 px-2">Prediction</th>
                  <th className="text-left py-3 px-2">Risk Score</th>
                  <th className="text-left py-3 px-2">Date</th>
                </tr>
              </thead>
              <tbody>
                {history.length ? history.map((scan) => (
                  <tr key={scan.id} className="border-b border-cyber-700/50 hover:bg-cyber-700/30">
                    <td className="py-3 px-2 font-mono text-gray-300 max-w-xs truncate">{scan.url}</td>
                    <td className="py-3 px-2"><PredictionBadge prediction={scan.prediction} /></td>
                    <td className="py-3 px-2 text-gray-300">{(scan.risk_score * 100).toFixed(1)}%</td>
                    <td className="py-3 px-2 text-gray-500">{new Date(scan.created_at).toLocaleString()}</td>
                  </tr>
                )) : (
                  <tr><td colSpan={4} className="py-8 text-center text-gray-500">No scan history yet.</td></tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </Layout>
  );
}
