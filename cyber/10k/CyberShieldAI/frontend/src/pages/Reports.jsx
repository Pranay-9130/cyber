import { useState } from 'react';
import Layout from '../components/Layout';
import { adminAPI } from '../services/api';

export default function Reports() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleDownload = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await adminAPI.generateReport();
      const url = window.URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }));
      const link = document.createElement('a');
      link.href = url;
      link.download = `cybershield_report_${Date.now()}.pdf`;
      link.click();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to generate report.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout title="Security Reports">
      <div className="max-w-2xl mx-auto">
        <div className="card text-center py-12">
          <span className="text-5xl mb-6 block">📄</span>
          <h2 className="text-2xl font-bold text-white mb-3">Generate Security Report</h2>
          <p className="text-gray-400 mb-8 max-w-md mx-auto">
            Download a comprehensive PDF report including your scan history,
            threat summary, and personalized security recommendations.
          </p>

          {error && (
            <div className="bg-red-900/30 border border-red-700 text-red-400 px-4 py-3 rounded-lg text-sm mb-6 max-w-md mx-auto">
              {error}
            </div>
          )}

          <button onClick={handleDownload} disabled={loading} className="btn-primary text-lg px-8">
            {loading ? 'Generating...' : 'Download PDF Report'}
          </button>
        </div>

        <div className="grid md:grid-cols-3 gap-6 mt-8">
          {[
            { title: 'Scan History', desc: 'Complete log of all URL scans with predictions and risk scores.' },
            { title: 'Threat Summary', desc: 'Breakdown of safe, suspicious, and phishing URL detections.' },
            { title: 'Recommendations', desc: 'Actionable security advice based on your threat profile.' },
          ].map((item) => (
            <div key={item.title} className="card">
              <h3 className="font-semibold text-white mb-2">{item.title}</h3>
              <p className="text-sm text-gray-400">{item.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </Layout>
  );
}
