import { Link } from 'react-router-dom';

export default function Landing() {
  return (
    <div className="min-h-screen bg-cyber-900">
      <nav className="border-b border-cyber-700 bg-cyber-800/50 backdrop-blur-md">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="text-2xl">🛡️</span>
            <span className="font-bold text-xl text-white">CyberShield AI</span>
          </div>
          <div className="flex items-center gap-4">
            <Link to="/login" className="text-gray-300 hover:text-white transition-colors">Login</Link>
            <Link to="/register" className="btn-primary">Get Started</Link>
          </div>
        </div>
      </nav>

      <section className="max-w-7xl mx-auto px-6 py-24 text-center">
        <div className="inline-flex items-center gap-2 bg-cyber-500/10 border border-cyber-500/30 rounded-full px-4 py-1.5 mb-8">
          <span className="w-2 h-2 bg-cyber-accent rounded-full animate-pulse"></span>
          <span className="text-sm text-cyber-300">AI-Powered Cybersecurity Platform</span>
        </div>
        <h1 className="text-5xl md:text-7xl font-bold text-white mb-6 leading-tight">
          Protect Your Digital<br />
          <span className="text-transparent bg-clip-text bg-gradient-to-r from-cyber-400 to-cyber-accent">
            World with AI
          </span>
        </h1>
        <p className="text-xl text-gray-400 max-w-2xl mx-auto mb-10">
          Detect phishing URLs, monitor threats in real-time, and secure your organization
          with advanced machine learning powered security intelligence.
        </p>
        <div className="flex items-center justify-center gap-4">
          <Link to="/register" className="btn-primary text-lg px-8 py-3">Start Free Trial</Link>
          <Link to="/login" className="btn-secondary text-lg px-8 py-3">Sign In</Link>
        </div>
      </section>

      <section className="max-w-7xl mx-auto px-6 py-16">
        <div className="grid md:grid-cols-3 gap-8">
          {[
            { icon: '🔍', title: 'Phishing Detection', desc: 'ML-powered URL analysis detects phishing, suspicious, and safe websites instantly.' },
            { icon: '📊', title: 'Threat Monitoring', desc: 'Real-time dashboard with charts, metrics, and activity tracking for complete visibility.' },
            { icon: '🔔', title: 'Smart Alerts', desc: 'Automated alerts for phishing URLs, failed logins, and suspicious activity patterns.' },
            { icon: '🔐', title: 'Secure Auth', desc: 'JWT authentication with bcrypt hashing, rate limiting, and account lockout protection.' },
            { icon: '📄', title: 'Security Reports', desc: 'Generate downloadable PDF reports with scan history and security recommendations.' },
            { icon: '⚙️', title: 'Admin Control', desc: 'Full admin panel to manage users, view scans, block threats, and generate reports.' },
          ].map((feature) => (
            <div key={feature.title} className="card hover:border-cyber-500/50 transition-all duration-300">
              <span className="text-3xl mb-4 block">{feature.icon}</span>
              <h3 className="text-lg font-semibold text-white mb-2">{feature.title}</h3>
              <p className="text-gray-400 text-sm">{feature.desc}</p>
            </div>
          ))}
        </div>
      </section>

      <footer className="border-t border-cyber-700 py-8 text-center text-gray-500 text-sm">
        <p>&copy; 2026 CyberShield AI. All rights reserved.</p>
      </footer>
    </div>
  );
}
