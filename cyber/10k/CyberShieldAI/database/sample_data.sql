-- Sample Data for CyberShield AI
-- Run AFTER starting the backend once (creates admin user with id=1)
-- Default admin: admin@cybershield.ai / Admin@123456

USE cybershield_ai;

-- Sample login logs for admin (user_id=1)
INSERT INTO login_logs (user_id, ip_address, status, login_time) VALUES
(1, '192.168.1.100', 'success', NOW() - INTERVAL 1 HOUR),
(1, '192.168.1.101', 'failed', NOW() - INTERVAL 3 HOUR);

-- Sample phishing scans for admin
INSERT INTO phishing_scans (user_id, url, prediction, risk_score, created_at) VALUES
(1, 'https://www.google.com', 'Safe', 0.05, NOW() - INTERVAL 1 DAY),
(1, 'http://secure-login-verify.tk/account', 'Phishing', 0.92, NOW() - INTERVAL 12 HOUR),
(1, 'https://github.com', 'Safe', 0.08, NOW() - INTERVAL 6 HOUR),
(1, 'http://paypal-secure-update.xyz/login', 'Phishing', 0.88, NOW() - INTERVAL 3 HOUR),
(1, 'http://suspicious-site123.net/verify', 'Suspicious', 0.65, NOW() - INTERVAL 1 HOUR);

-- Sample alerts
INSERT INTO alerts (user_id, title, message, severity, status, created_at) VALUES
(1, 'Phishing URL Detected', 'A phishing URL was detected during your recent scan: http://secure-login-verify.tk/account', 'Critical', 'active', NOW() - INTERVAL 12 HOUR),
(1, 'Multiple Failed Logins', 'Multiple failed login attempts detected from IP 192.168.1.101', 'High', 'active', NOW() - INTERVAL 3 HOUR),
(1, 'Suspicious Activity', 'Suspicious URL scan detected with elevated risk score', 'Medium', 'acknowledged', NOW() - INTERVAL 1 HOUR);
