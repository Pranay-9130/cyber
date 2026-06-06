import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const navItems = [
  { to: '/dashboard', label: 'Dashboard', icon: '📊' },
  { to: '/scanner', label: 'URL Scanner', icon: '🔍' },
  { to: '/scanner/email', label: 'Email Scanner', icon: '📧' },
  { to: '/scanner/message', label: 'Message Scanner', icon: '💬' },
  { to: '/monitoring', label: 'Threat Monitoring', icon: '🛡️' },
  { to: '/alerts', label: 'Alerts', icon: '🔔' },
  { to: '/reports', label: 'Reports', icon: '📄' },
];

const adminItems = [
  { to: '/admin', label: 'Admin Panel', icon: '⚙️' },
];

export default function Sidebar({ open, onClose }) {
  const { user, logout, isAdmin } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const linkClass = ({ isActive }) =>
    `flex items-center gap-3 px-4 py-3 rounded-lg transition-all duration-200 ${
      isActive
        ? 'bg-cyber-500/20 text-cyber-300 border border-cyber-500/30'
        : 'text-gray-400 hover:bg-cyber-700 hover:text-gray-200'
    }`;

  return (
    <>
      {open && (
        <div className="fixed inset-0 bg-black/50 z-40 lg:hidden" onClick={onClose} />
      )}
      <aside
        className={`fixed top-0 left-0 h-full w-64 bg-cyber-800 border-r border-cyber-700 z-50 transform transition-transform duration-300 lg:translate-x-0 ${
          open ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="p-6 border-b border-cyber-700">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-cyber-500/20 rounded-lg flex items-center justify-center">
              <span className="text-xl">🛡️</span>
            </div>
            <div>
              <h1 className="font-bold text-white text-lg">CyberShield</h1>
              <p className="text-xs text-cyber-accent">AI Security Platform</p>
            </div>
          </div>
        </div>

        <nav className="p-4 space-y-1">
          {navItems.map((item) => (
            <NavLink key={item.to} to={item.to} className={linkClass} onClick={onClose}>
              <span>{item.icon}</span>
              <span className="font-medium">{item.label}</span>
            </NavLink>
          ))}
          {isAdmin && (
            <>
              <div className="pt-4 pb-2">
                <p className="px-4 text-xs text-gray-500 uppercase tracking-wider">Admin</p>
              </div>
              {adminItems.map((item) => (
                <NavLink key={item.to} to={item.to} className={linkClass} onClick={onClose}>
                  <span>{item.icon}</span>
                  <span className="font-medium">{item.label}</span>
                </NavLink>
              ))}
            </>
          )}
        </nav>

        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-cyber-700">
          <div className="flex items-center gap-3 mb-3 px-2">
            <div className="w-8 h-8 bg-cyber-500 rounded-full flex items-center justify-center text-sm font-bold">
              {user?.name?.charAt(0)?.toUpperCase()}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-white truncate">{user?.name}</p>
              <p className="text-xs text-gray-500 truncate">{user?.email}</p>
            </div>
          </div>
          <button onClick={handleLogout} className="w-full btn-secondary text-sm">
            Sign Out
          </button>
        </div>
      </aside>
    </>
  );
}
