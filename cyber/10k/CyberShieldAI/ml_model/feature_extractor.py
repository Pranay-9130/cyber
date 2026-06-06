"""
Extract URL features matching the Kaggle Phishing Website Detection Dataset.
Dataset: https://www.kaggle.com/datasets/arnavs19/phishing-websites-dataset
"""

import re
from urllib.parse import urlparse

EMAIL_PATTERN = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
IP_PATTERN = re.compile(r'^(\d{1,3}\.){3}\d{1,3}$')
SHORTENER_DOMAINS = {'bit.ly', 'tinyurl.com', 'goo.gl', 't.co', 'ow.ly', 'is.gd', 'buff.ly'}


def _count_char(text: str, char: str) -> int:
    return text.count(char) if text else 0


def _parse_url_parts(url: str) -> dict:
    url = url.strip()
    if not url.startswith(('http://', 'https://')):
        url = 'http://' + url

    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    path = parsed.path or ''
    params = parsed.query or ''

    if path and path != '/':
        segments = [s for s in path.split('/') if s]
        file_part = segments[-1] if segments else ''
        directory = '/' + '/'.join(segments[:-1]) if len(segments) > 1 else '/'
        if not segments[:-1]:
            directory = '/'
    else:
        directory = '/'
        file_part = ''

    tld = ''
    if domain and '.' in domain:
        tld = domain.rsplit('.', 1)[-1]

    return {
        'url': url,
        'domain': domain,
        'directory': directory,
        'file': file_part,
        'params': params,
        'tld': tld,
    }


def extract_features_from_url(url: str) -> dict:
    """Extract URL-parseable features matching Kaggle dataset column names."""
    parts = _parse_url_parts(url)
    url_str = parts['url']
    domain = parts['domain']
    directory = parts['directory']
    file_part = parts['file']
    params = parts['params']
    tld = parts['tld']

    char_features = {}
    for section, text in [('url', url_str), ('domain', domain), ('directory', directory),
                          ('file', file_part), ('params', params)]:
        for char, name in [
            ('.', 'dot'), ('-', 'hyphen'), ('_', 'underline'), ('/', 'slash'),
            ('?', 'questionmark'), ('=', 'equal'), ('@', 'at'), ('&', 'and'),
            ('!', 'exclamation'), (' ', 'space'), ('~', 'tilde'), (',', 'comma'),
            ('+', 'plus'), ('*', 'asterisk'), ('#', 'hashtag'), ('$', 'dollar'),
            ('%', 'percent'),
        ]:
            char_features[f'qty_{name}_{section}'] = _count_char(text, char)

    features = {
        **char_features,
        'qty_tld_url': len(tld),
        'length_url': len(url_str),
        'qty_vowels_domain': sum(1 for c in domain if c in 'aeiou'),
        'domain_length': len(domain),
        'domain_in_ip': 1 if IP_PATTERN.match(domain.split(':')[0]) else 0,
        'server_client_domain': 1 if any(k in domain for k in ('server', 'client')) else 0,
        'directory_length': len(directory),
        'file_length': len(file_part),
        'params_length': len(params),
        'tld_present_params': 1 if tld and tld in params else 0,
        'qty_params': len(params.split('&')) if params else 0,
        'email_in_url': 1 if EMAIL_PATTERN.search(url_str) else 0,
        'url_shortened': 1 if any(s in domain for s in SHORTENER_DOMAINS) else 0,
    }

    return features


# External/dynamic features from dataset — filled with training medians at inference
EXTERNAL_FEATURES = [
    'time_response', 'domain_spf', 'asn_ip', 'time_domain_activation',
    'time_domain_expiration', 'qty_ip_resolved', 'qty_nameservers',
    'qty_mx_servers', 'ttl_hostname', 'tls_ssl_certificate',
    'qty_redirects', 'url_google_index', 'domain_google_index',
]

# All features extractable from URL string alone (no DNS/external lookups)
URL_EXTRACTABLE = None  # populated dynamically


def get_url_extractable_feature_names() -> set:
    """Return feature names that can be derived from a URL string."""
    sample = extract_features_from_url('https://example.com/path?q=1')
    return set(sample.keys())


def build_feature_vector(url: str, feature_names: list, feature_medians: dict) -> list:
    """Build ordered feature vector for model prediction."""
    extracted = extract_features_from_url(url)
    vector = []
    for name in feature_names:
        if name in extracted:
            vector.append(extracted[name])
        elif name in feature_medians:
            vector.append(feature_medians[name])
        else:
            vector.append(0)
    return vector
