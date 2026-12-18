"""JSON-compatible YAML configuration; environment overrides; no secrets on disk."""
import json, os
from pathlib import Path
from functools import lru_cache

@lru_cache(maxsize=1)
def load_config():
    cfg = json.loads(Path(__file__).with_name('config.yaml').read_text())
    g, a = cfg['gcp'], cfg['app']
    g['project'] = os.getenv('GOOGLE_CLOUD_PROJECT', g['project'])
    g['location'] = os.getenv('GOOGLE_CLOUD_LOCATION', g['location'])
    g['model'] = os.getenv('GEMINI_MODEL', g['model'])
    a['host'] = os.getenv('HOST', '0.0.0.0' if 'PORT' in os.environ else a['host'])
    a['port'] = int(os.getenv('PORT', a['port']))
    a['mode'] = os.getenv('APP_MODE', a['mode'])
    if a['mode'] not in ('offline', 'vertex'): raise ValueError('Invalid APP_MODE')
    return cfg

def vertex_settings():
    g = load_config()['gcp']
    if not all(g.values()): raise ValueError('Configure GCP project, location and approved Gemini model')
    token = os.getenv('GOOGLE_ACCESS_TOKEN')
    if not token:
        import google.auth
        from google.auth.transport.requests import Request
        credentials, _ = google.auth.default(scopes=['https://www.googleapis.com/auth/cloud-platform'])
        credentials.refresh(Request())
        token = credentials.token
    return g['project'], g['location'], g['model'], token
