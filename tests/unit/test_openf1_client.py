"""Unit tests for OpenF1Client (UT-01: pacing, retries, HTTP/network/JSON handling)."""

from __future__ import annotations

import json
from typing import Any
import pytest
import requests

from src.ingestion.client import OpenF1Client, OpenF1ClientError, PayloadValidationError


class _FakeResponse:
    def __init__(self, status_code: int, payload: Any = None, text: str = "", headers: dict[str, str] | None = None):
        self.status_code = status_code
        self._payload = payload
        self.text = text if text else (json.dumps(payload) if payload is not None else "")
        self.headers = headers or {}

    def json(self) -> Any:
        if self._payload is None and self.text:
            return json.loads(self.text)
        if self._payload is None:
            raise ValueError("Empty body")
        return self._payload


class _FakeSession:
    def __init__(self, outcomes: list[Any]):
        self.outcomes = list(outcomes)
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def get(self, url: str, params: dict[str, Any] | None = None, timeout: float = 30.0) -> _FakeResponse:
        self.calls.append((url, dict(params or {})))
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def test_ut01_valid_json_list_and_pacing() -> None:
    sleeps: list[float] = []
    clock = [100.0]

    def fake_monotonic() -> float:
        return clock[0]

    def fake_sleep(seconds: float) -> None:
        sleeps.append(seconds)
        clock[0] += seconds

    session = _FakeSession([
        _FakeResponse(200, [{"session_key": 9693}]),
        _FakeResponse(200, [{"session_key": 9998}]),
    ])
    client = OpenF1Client(
        request_delay_seconds=2.1,
        session=session,  # type: ignore[arg-type]
        sleep_fn=fake_sleep,
        monotonic_fn=fake_monotonic,
    )

    first = client.get("sessions", year=2025)
    clock[0] += 0.5
    second = client.get("sessions", year=2025)

    assert first.data == [{"session_key": 9693}]
    assert second.attempts == 1
    assert len(sleeps) == 1
    assert pytest.approx(sleeps[0], abs=1e-6) == 1.6


def test_ut01_retries_429_with_retry_after_then_succeeds() -> None:
    sleeps: list[float] = []
    session = _FakeSession([
        _FakeResponse(429, text="rate limited", headers={"Retry-After": "4"}),
        _FakeResponse(200, [{"ok": True}]),
    ])
    client = OpenF1Client(
        request_delay_seconds=2.0,
        max_retries=2,
        backoff_base_seconds=1.0,
        session=session,  # type: ignore[arg-type]
        sleep_fn=sleeps.append,
    )

    resp = client.get("drivers", session_key=9693)
    assert resp.attempts == 2
    assert resp.data == [{"ok": True}]
    assert sleeps[0] == 4.0


def test_ut01_retries_5xx_and_raises_after_exhaustion() -> None:
    sleeps: list[float] = []
    session = _FakeSession([
        _FakeResponse(503, text="unavailable"),
        _FakeResponse(502, text="bad gateway"),
        _FakeResponse(500, text="server error"),
    ])
    client = OpenF1Client(
        request_delay_seconds=0.0,
        max_retries=2,
        backoff_base_seconds=0.5,
        session=session,  # type: ignore[arg-type]
        sleep_fn=sleeps.append,
    )

    with pytest.raises(OpenF1ClientError) as exc_info:
        client.get("pit", session_key=9693)

    assert exc_info.value.status_code == 500
    assert exc_info.value.attempts == 3
    assert sleeps == [0.5, 1.0]


def test_ut01_retries_timeout_and_fails_immediately_on_404() -> None:
    sleeps: list[float] = []
    session = _FakeSession([
        requests.Timeout("read timed out"),
        _FakeResponse(404, text="not found"),
    ])
    client = OpenF1Client(
        request_delay_seconds=0.0,
        max_retries=2,
        backoff_base_seconds=0.25,
        session=session,  # type: ignore[arg-type]
        sleep_fn=sleeps.append,
    )

    with pytest.raises(OpenF1ClientError) as exc_info:
        client.get("unknown", session_key=1)

    assert exc_info.value.status_code == 404
    assert exc_info.value.attempts == 2
    assert sleeps == [0.25]


def test_ut01_rejects_non_list_or_malformed_json() -> None:
    session = _FakeSession([
        _FakeResponse(200, {"error": "not a list"}),
        _FakeResponse(200, text="{broken json"),
        _FakeResponse(200, [123]),
    ])
    client = OpenF1Client(
        request_delay_seconds=0.0,
        max_retries=0,
        session=session,  # type: ignore[arg-type]
    )

    with pytest.raises(PayloadValidationError, match="Expected JSON list"):
        client.get("meetings")
    with pytest.raises(PayloadValidationError, match="Invalid JSON"):
        client.get("meetings")
    with pytest.raises(PayloadValidationError, match="Expected JSON object"):
        client.get("meetings")
