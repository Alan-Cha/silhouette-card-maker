"""ArkhamDB transport settings shared by its adapters."""
from plugins.abstraction_base.infrastructure.WebRequest import DEFAULT_WEB_HEADERS, RequestPolicy

ARKHAM_POLICY = RequestPolicy(follow_redirects=True, timeout=60, raise_errors=True)
API_BASE = 'https://arkhamdb.com/api/public'
ARKHAM_JSON_HEADERS = dict(DEFAULT_WEB_HEADERS, accept='application/json')
