"""
UCI / classic phishing feature extraction (phishing.csv schema).
Values: -1 (legitimate), 0 (neutral), 1 (suspicious/phishing)
"""

import re
from urllib.parse import urlparse

from feature_extractor import SHORTENER_DOMAINS, IP_PATTERN, EMAIL_PATTERN

UCI_FEATURE_NAMES = [
    'UsingIP', 'LongURL', 'ShortURL', 'Symbol@', 'Redirecting//', 'PrefixSuffix-',
    'SubDomains', 'HTTPS', 'DomainRegLen', 'Favicon', 'NonStdPort', 'HTTPSDomainURL',
    'RequestURL', 'AnchorURL', 'LinksInScriptTags', 'ServerFormHandler', 'InfoEmail',
    'AbnormalURL', 'WebsiteForwarding', 'StatusBarCust', 'DisableRightClick',
    'UsingPopupWindow', 'IframeRedirection', 'AgeofDomain', 'DNSRecording',
    'WebsiteTraffic', 'PageRank', 'GoogleIndex', 'LinksPointingToPage', 'StatsReport',
]

# Features that require fetching the webpage — imputed from training medians at inference
UCI_WEB_ONLY_FEATURES = {
    'Favicon', 'RequestURL', 'AnchorURL', 'LinksInScriptTags', 'ServerFormHandler',
    'WebsiteForwarding', 'StatusBarCust', 'DisableRightClick', 'UsingPopupWindow',
    'IframeRedirection', 'AgeofDomain', 'DNSRecording', 'WebsiteTraffic',
    'PageRank', 'GoogleIndex', 'LinksPointingToPage', 'StatsReport',
}


def extract_uci_features_from_url(url: str) -> dict:
    """Heuristic UCI feature extraction from URL string only."""
    url = url.strip()
    if not url.startswith(('http://', 'https://')):
        url = 'http://' + url

    parsed = urlparse(url)
    domain = (parsed.netloc or '').lower()
    host = domain.split(':')[0]
    path = parsed.path or ''
    full = url.lower()

    subdomains = max(0, host.count('.') - 1) if host else 0
    domain_reg = host.rsplit('.', 1)[0] if '.' in host else host

    if subdomains > 2:
        sub_domains_val = 1
    elif subdomains == 1:
        sub_domains_val = -1
    else:
        sub_domains_val = 0

    port = parsed.port
    has_non_std_port = port is not None and port not in (80, 443)

    return {
        'UsingIP': 1 if IP_PATTERN.match(host) else -1,
        'LongURL': 1 if len(url) > 75 else -1,
        'ShortURL': 1 if any(s in domain for s in SHORTENER_DOMAINS) else -1,
        'Symbol@': 1 if '@' in full.split('://', 1)[-1] else -1,
        'Redirecting//': 1 if '//' in path else -1,
        'PrefixSuffix-': 1 if domain_reg.startswith('-') or domain_reg.endswith('-') or '-' in domain_reg else -1,
        'SubDomains': sub_domains_val,
        'HTTPS': 1 if parsed.scheme == 'https' else -1,
        'DomainRegLen': 1 if len(domain_reg) > 25 or (0 < len(domain_reg) < 4) else -1,
        'NonStdPort': 1 if has_non_std_port else -1,
        'HTTPSDomainURL': 1 if 'https' in domain else -1,
        'InfoEmail': 1 if EMAIL_PATTERN.search(full) else -1,
        'AbnormalURL': 1 if '%' in full or '..' in path else -1,
    }


def build_uci_feature_vector(url: str, feature_names: list, feature_medians: dict) -> list:
    """Build ordered UCI feature vector for model prediction."""
    extracted = extract_uci_features_from_url(url)
    vector = []
    for name in feature_names:
        if name in extracted:
            vector.append(extracted[name])
        elif name in feature_medians:
            vector.append(feature_medians[name])
        else:
            vector.append(0)
    return vector
