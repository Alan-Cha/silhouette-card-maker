from __future__ import annotations

from asyncio import sleep
from contextlib import asynccontextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import TYPE_CHECKING, Any, Mapping

from httpx import URL, AsyncClient, HTTPStatusError, InvalidURL, RequestError, Response

if TYPE_CHECKING:
    # Cloudscraper uses requests; keep that optional dependency runtime-lazy.
    from requests import Response as RequestsResponse


DEFAULT_WEB_HEADERS: Mapping[str, str] = MappingProxyType({
    'user-agent': 'silhouette-card-maker/0.1', 'accept': '*/*',
})


@dataclass
class _RequestSession:
    client: AsyncClient | None = None
    owns_client: bool = True
    metadata: dict = field(default_factory=dict)


_session: ContextVar[_RequestSession | None] = ContextVar('request_session', default=None)


@asynccontextmanager
async def request_session(client: AsyncClient | None = None):
    """Reuse a scoped client; close only clients owned by the scope."""
    current = _session.get()
    if current is not None and (client is None or client is current.client):
        yield
        return
    state = _RequestSession(client=client, owns_client=client is None)
    token = _session.set(state)
    try:
        yield
    finally:
        try:
            if state.owns_client and state.client is not None:
                await state.client.aclose()
        finally:
            _session.reset(token)


async def memoized_lookup(key, loader):
    """Reuse successful metadata lookups within a deck operation, never across runs."""
    state = _session.get()
    if state is None:
        return await loader()
    if key not in state.metadata:
        result = await loader()
        if result is not None:
            state.metadata[key] = result
        return result
    return state.metadata[key]


def request_metadata_map(key, standalone: dict) -> dict:
    """A mutable per-operation metadata map, with a standalone caller fallback."""
    state = _session.get()
    return standalone if state is None else state.metadata.setdefault(key, {})


@dataclass(frozen=True)
class RequestPolicy:
    """Provider-specific transport behavior."""
    follow_redirects: bool = False
    timeout: float | None = None
    retries: int = 0
    retry_statuses: frozenset[int] = frozenset()
    retry_request_errors: bool = False
    retry_delay: float = 0
    success_delay: float = 0.075
    raise_errors: bool = False

    def __post_init__(self):
        if self.retries < 0 or self.retry_delay < 0 or self.success_delay < 0:
            raise ValueError('Retry counts and delays must be nonnegative')


DEFAULT_REQUEST_POLICY = RequestPolicy()


def _diagnostic_url(url: str | URL) -> str:
    """Keep the endpoint, not user info, query parameters or fragments."""
    try:
        return str(URL(url).copy_with(username=None, password=None, query=None, fragment=None))
    except (InvalidURL, ValueError):
        return '(unavailable URL)'


def decode_json_response(response: Response | RequestsResponse, request_url: str) -> Any:
    """Decode an API response; report transport context if its body is not JSON.

    A successful HTTP status is not proof of a JSON response. Do not expose
    response bodies or URL credentials (which may include private information).
    Valid JSON is accepted even if the server labels its content type incorrectly.
    Preserve the native response decoder for both HTTPX and Cloudscraper.
    """
    try:
        return response.json()
    except ValueError:
        try:
            final_url = response.url or request_url
        except RuntimeError:
            final_url = request_url
        content_type = response.headers.get('content-type', 'not provided')
        body_kind = 'empty response' if not response.content.strip() else 'invalid JSON'
        if body_kind != 'empty response' and (
                'text/html' in content_type.lower() or response.content.lstrip().startswith(b'<')):
            body_kind = 'HTML or markup response'
        raise ValueError(
            f'Expected JSON from {_diagnostic_url(request_url)}; received {body_kind} '
            f'(HTTP {response.status_code}, Content-Type: {content_type}, '
            f'{len(response.content)} bytes, final URL: {_diagnostic_url(final_url)}, '
            f'redirects: {len(response.history)}). '
            'Check whether the API is accessible without signing in.'
        ) from None


async def perform_web_request(
    request_url: str | None,
    *,
    method: str = 'GET',
    headers: Mapping[str, str] | None = None,
    params: Mapping[str, Any] | None = None,
    json: Any = None,
    policy: RequestPolicy = DEFAULT_REQUEST_POLICY,
    client=None,
    sleeper=None,
) -> Response | None:
    """Make a request with native HTTP options and a scoped client.

    Explicitly injected clients remain caller-owned.
    """
    if not request_url:
        return None
    sleeper = sleep if sleeper is None else sleeper
    kwargs: dict[str, Any] = {
        'headers': dict(DEFAULT_WEB_HEADERS if headers is None else headers),
        'follow_redirects': policy.follow_redirects,
    }
    if policy.timeout is not None:
        kwargs['timeout'] = policy.timeout
    if params is not None:
        kwargs['params'] = params
    if json is not None:
        kwargs['json'] = json

    async with request_session():
        if client is None:
            state = _session.get()
            if state.client is None:
                state.client = AsyncClient()
            client = state.client

        last_error = None
        for attempt in range(policy.retries + 1):
            try:
                response = await client.request(method, request_url, **kwargs)
                response.raise_for_status()
            except HTTPStatusError as error:
                last_error = error
                retry = error.response.status_code in policy.retry_statuses
            except RequestError as error:
                last_error = error
                retry = policy.retry_request_errors
            else:
                if policy.success_delay:
                    await sleeper(policy.success_delay)
                return response
            if not retry or attempt == policy.retries:
                break
            if policy.retry_delay:
                await sleeper(policy.retry_delay)

        if last_error is not None:
            if policy.raise_errors:
                raise last_error
            print(f'Issue sending web request: {last_error}')
        return None
