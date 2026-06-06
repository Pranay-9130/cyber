import { useState } from 'react';
import Layout from '../components/Layout';
import { scanAPI } from '../services/api';
import { PredictionBadge, SeverityBadge } from '../components/Badge';

export default function EmailScanner() {
  const [emailContent, setEmailContent] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleScan = async () => {
    if (!emailContent.trim()) {
      setError('Please enter email content to scan');
      return;
    }

    if (emailContent.length > 50000) {
      setError('Email content is too long (max 50,000 characters)');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await scanAPI.scanEmail(emailContent);
      setResult(response.data);
    } catch (err) {
      setError(
        err.response?.data?.error ||
        err.message ||
        'Failed to scan email'
      );
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setEmailContent('');
    setResult(null);
    setError(null);
  };

  const getRiskLevelColor = (riskLevel) => {
    const colors = {
      LOW: 'text-green-600 bg-green-100',
      LOW_MEDIUM: 'text-lime-600 bg-lime-100',
      MEDIUM: 'text-yellow-600 bg-yellow-100',
      MEDIUM_HIGH: 'text-orange-600 bg-orange-100',
      HIGH: 'text-red-600 bg-red-100',
    };
    return colors[riskLevel] || colors.MEDIUM;
  };

  return (
    <Layout title="Email Phishing Scanner">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Input Section */}
        <div className="lg:col-span-1">
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-bold text-gray-800 mb-4">
              📧 Email Scanner
            </h2>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Email Content
                </label>
                <textarea
                  value={emailContent}
                  onChange={(e) => setEmailContent(e.target.value)}
                  placeholder="Paste email content here..."
                  disabled={loading}
                  className="w-full h-64 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-cyber-500 focus:border-transparent resize-none disabled:bg-gray-100 text-gray-900 placeholder-gray-400"
                />
                <div className="text-xs text-gray-500 mt-1">
                  {emailContent.length}/50,000 characters
                </div>
              </div>

              <div className="flex gap-2">
                <button
                  onClick={handleScan}
                  disabled={loading || !emailContent.trim()}
                  className="flex-1 bg-cyber-600 hover:bg-cyber-700 disabled:bg-gray-400 text-white font-semibold py-2 px-4 rounded-lg transition"
                >
                  {loading ? 'Scanning...' : 'Scan Email'}
                </button>
                <button
                  onClick={handleClear}
                  disabled={loading}
                  className="flex-1 bg-gray-300 hover:bg-gray-400 disabled:bg-gray-400 text-gray-800 font-semibold py-2 px-4 rounded-lg transition"
                >
                  Clear
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* Results Section */}
        <div className="lg:col-span-2">
          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
              <p className="text-red-800 font-semibold">❌ Error</p>
              <p className="text-red-700">{error}</p>
            </div>
          )}

          {result && (
            <div className="bg-white rounded-lg shadow-md p-6">
              <div className="space-y-6">
                {/* Verdict Section */}
                <div className="border-b pb-4">
                  <h3 className="text-lg font-bold text-gray-800 mb-3">
                    Scan Result
                  </h3>

                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <p className="text-sm text-gray-600 mb-1">Verdict</p>
                      <PredictionBadge
                        prediction={result.result.label}
                        size="lg"
                      />
                    </div>

                    <div>
                      <p className="text-sm text-gray-600 mb-1">Risk Level</p>
                      <div
                        className={`inline-block px-3 py-1 rounded-full font-semibold text-sm ${getRiskLevelColor(
                          result.result.risk_level
                        )}`}
                      >
                        {result.result.risk_level}
                      </div>
                    </div>

                    <div>
                      <p className="text-sm text-gray-600 mb-1">Confidence</p>
                      <p className="text-xl font-bold text-gray-800">
                        {(result.result.confidence * 100).toFixed(1)}%
                      </p>
                    </div>

                    <div>
                      <p className="text-sm text-gray-600 mb-1">Risk Score</p>
                      <div className="flex items-center gap-2">
                        <div className="w-24 bg-gray-200 rounded-full h-2">
                          <div
                            className={`h-2 rounded-full ${
                              result.result.risk_score < 30
                                ? 'bg-green-500'
                                : result.result.risk_score < 60
                                ? 'bg-yellow-500'
                                : 'bg-red-500'
                            }`}
                            style={{
                              width: `${result.result.risk_score}%`,
                            }}
                          ></div>
                        </div>
                        <span className="font-bold text-gray-800">
                          {result.result.risk_score}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Explanation Section */}
                <div className="border-b pb-4">
                  <h3 className="text-sm font-bold text-gray-800 mb-2">
                    Analysis
                  </h3>
                  <p className="text-gray-700 bg-gray-50 p-3 rounded">
                    {result.result.explanation}
                  </p>
                </div>

                {/* Indicators Section */}
                {Object.keys(result.result.indicators).length > 0 && (
                  <div>
                    <h3 className="text-sm font-bold text-gray-800 mb-3">
                      🚩 Detected Indicators
                    </h3>
                    <div className="flex flex-wrap gap-2">
                      {Object.entries(result.result.indicators).map(
                        ([indicator, score]) => (
                          <div
                            key={indicator}
                            className="bg-red-100 text-red-800 px-3 py-1 rounded-full text-sm font-medium"
                          >
                            {indicator}
                            <span className="ml-1 opacity-70">
                              ({(score * 100).toFixed(0)}%)
                            </span>
                          </div>
                        )
                      )}
                    </div>
                  </div>
                )}

                {/* Model Info */}
                <div className="text-xs text-gray-500 bg-gray-50 p-2 rounded">
                  <p>Model: {result.model_info.name}</p>
                  <p>
                    Scanned at:{' '}
                    {new Date(result.timestamp).toLocaleString()}
                  </p>
                </div>
              </div>
            </div>
          )}

          {!result && !error && (
            <div className="bg-gray-50 rounded-lg border-2 border-dashed border-gray-300 p-8 text-center">
              <p className="text-gray-500 mb-2">📧 Results will appear here</p>
              <p className="text-sm text-gray-400">
                Paste email content and click scan to begin analysis
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Instructions Card */}
      <div className="mt-6 bg-blue-50 border border-blue-200 rounded-lg p-4">
        <h4 className="font-semibold text-blue-900 mb-2">💡 How to Use</h4>
        <ul className="text-sm text-blue-800 space-y-1 list-disc list-inside">
          <li>Copy the complete email content (subject + body)</li>
          <li>Paste it into the text area</li>
          <li>Click 'Scan Email' to analyze the content</li>
          <li>Review the verdict, confidence score, and detected indicators</li>
          <li>Take appropriate action based on the risk level</li>
        </ul>
      </div>
    </Layout>
  );
}
