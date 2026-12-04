"""Resilient HTTP client for the OpenF1 historical REST API."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import logging
import time
from typing import Any, Callable, Optional

import requests


logger = logging.getLogger(__name__)

RETRYABLE_STATUS_CODES = frozenset({429, 500, 502, 503, 504})


class OpenF1ClientError(RuntimeError):
    """Raised when an OpenF1 API request fails after bounded retries."""

    def __init__(
        self,
        message: str,
        *,
        endpoint: str,
        status_code: Optional[int] = None,
        attempts: int = 1,
    ) -> None:
        super().__init__(message)
        self.endpoint = endpoint
        self.status_code = status_code
        self.attempts = attempts


class PayloadValidationError(OpenF1ClientError):
    """Raised when an OpenF1 response does not match the expected JSON list-of-dicts shape."""


@dataclass(frozen=True)
class EndpointResponse:
    """Structured response metadata and payload returned by OpenF1Client."""

    endpoint: str
    params: dict[str, Any]
    data: list[dict[str, Any]]
    status_code: int
    elapsed_ms: float
    attempts: int
    fetched_at_utc: str


class OpenF1Client:
    """Rate-limited, retry-capable OpenF1 REST client."""

    def __init__(
        self,
        base_url: str = "https://api.openf1.org/v1",
        *,
        request_delay_seconds: float = 2.1,
        timeout_seconds: float = 30.0,
        max_retries: int = 3,
        backoff_base_seconds: float = 2.0,
        session: Optional[requests.Session] = None,
        sleep_fn: Callable[[float], None] = time.sleep,
        monotonic_fn: Callable[[], float] = time.monotonic,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.request_delay_seconds = request_delay_seconds
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.backoff_base_seconds = backoff_base_seconds
        self._session = session or requests.Session()
        self._sleep = sleep_fn
        self._monotonic = monotonic_fn
        self._last_request_ts: Optional[float] = None

    def _pace_request(self) -> None:
        if self._last_request_ts is None or self.request_delay_seconds <= 0:
            return
        elapsed = self._monotonic() - self._last_request_ts
        remaining = self.request_delay_seconds - elapsed
        if remaining > 0:
            logger.debug("Pacing OpenF1 request for %.2fs", remaining)
            self._sleep(remaining)

    def _retry_wait_seconds(self, attempt_index: int, response: Optional[requests.Response]) -> float:
        if response is not None:
            retry_after = response.headers.get("Retry-After")
            if retry_after is not None:
                try:
                    parsed = float(retry_after)
                    if parsed >= 0:
                        return max(parsed, self.request_delay_seconds)
                except ValueError:
                    pass
        backoff = self.backoff_base_seconds * (2 ** attempt_index)
        return max(backoff, self.request_delay_seconds)

    @staticmethod
    def _validate_payload(endpoint: str, raw_text: str, response: requests.Response, attempts: int) -> list[dict[str, Any]]:
        try:
            payload = response.json()
        except ValueError as exc:
            snippet = raw_text[:200].replace("\n", " ")
            raise PayloadValidationError(
                f"Invalid JSON from {endpoint}: {exc} (body={snippet!r})",
                endpoint=endpoint,
                status_code=response.status_code,
                attempts=attempts,
            ) from exc

        if not isinstance(payload, list):
            raise PayloadValidationError(
                f"Expected JSON list from {endpoint}, got {type(payload).__name__}",
                endpoint=endpoint,
                status_code=response.status_code,
                attempts=attempts,
            )

        for index, item in enumerate(payload):
            if not isinstance(item, dict):
                raise PayloadValidationError(
                    f"Expected JSON object at {endpoint}[{index}], got {type(item).__name__}",
                    endpoint=endpoint,
                    status_code=response.status_code,
                    attempts=attempts,
                )
        return payload

    def get(self, endpoint: str, **params: Any) -> EndpointResponse:
        """Fetch one OpenF1 endpoint with pacing, bounded retries, and shape validation."""
        clean_endpoint = endpoint.lstrip("/")
        url = f"{self.base_url}/{clean_endpoint}"
        total_attempts = self.max_retries + 1

        for attempt in range(total_attempts):
            attempt_number = attempt + 1
            self._pace_request()
            started = self._monotonic()
            response: Optional[requests.Response] = None

            try:
                response = self._session.get(url, params=params, timeout=self.timeout_seconds)
                self._last_request_ts = self._monotonic()
                elapsed_ms = (self._last_request_ts - started) * 1000.0

                if response.status_code in RETRYABLE_STATUS_CODES:
                    if attempt < self.max_retries:
                        wait_s = self._retry_wait_seconds(attempt, response)
                        logger.warning(
                            "Retryable HTTP %s on %s %s (attempt %d/%d); waiting %.2fs",
                            response.status_code,
                            clean_endpoint,
                            params,
                            attempt_number,
                            total_attempts,
                            wait_s,
                        )
                        self._sleep(wait_s)
                        continue
                    raise OpenF1ClientError(
                        f"HTTP {response.status_code} on {clean_endpoint} {params} after {attempt_number} attempts",
                        endpoint=clean_endpoint,
                        status_code=response.status_code,
                        attempts=attempt_number,
                    )

                if response.status_code >= 400:
                    snippet = response.text[:200].replace("\n", " ")
                    raise OpenF1ClientError(
                        f"HTTP {response.status_code} on {clean_endpoint} {params}: {snippet}",
                        endpoint=clean_endpoint,
                        status_code=response.status_code,
                        attempts=attempt_number,
                    )

                data = self._validate_payload(clean_endpoint, response.text, response, attempt_number)
                return EndpointResponse(
                    endpoint=clean_endpoint,
                    params=dict(params),
                    data=data,
                    status_code=response.status_code,
                    elapsed_ms=round(elapsed_ms, 2),
                    attempts=attempt_number,
                    fetched_at_utc=datetime.now(timezone.utc).isoformat(),
                )

            except requests.RequestException as exc:
                self._last_request_ts = self._monotonic()
                if attempt < self.max_retries:
                    wait_s = self._retry_wait_seconds(attempt, response)
                    logger.warning(
                        "Network error on %s %s (attempt %d/%d): %s; waiting %.2fs",
                        clean_endpoint,
                        params,
                        attempt_number,
                        total_attempts,
                        exc,
                        wait_s,
                    )
                    self._sleep(wait_s)
                    continue
                raise OpenF1ClientError(
                    f"Request failed on {clean_endpoint} {params} after {attempt_number} attempts: {exc}",
                    endpoint=clean_endpoint,
                    status_code=response.status_code if response is not None else None,
                    attempts=attempt_number,
                ) from exc

        raise OpenF1ClientError(
            f"Exhausted retries on {clean_endpoint} {params}",
            endpoint=clean_endpoint,
            attempts=total_attempts,
        )
