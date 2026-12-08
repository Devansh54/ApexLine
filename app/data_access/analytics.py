"""Cached analytics adapter calling approved P3 SQL contracts and query runner."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pandas as pd
import streamlit as st

from app.data_access.database import get_engine
from src.analytics import contracts, query_runner


@st.cache_data(ttl=300, show_spinner=False)
def _cached_contract_call(contract_name: str, args: tuple[Any, ...], sorted_kwargs: tuple[tuple[str, Any], ...]) -> pd.DataFrame:
    contract_fn = getattr(contracts, contract_name)
    engine = get_engine()
    return contract_fn(*args, engine=engine, **dict(sorted_kwargs))


@st.cache_data(ttl=300, show_spinner=False)
def _cached_numbered_query(query_number: int, sorted_params: tuple[tuple[str, Any], ...]) -> pd.DataFrame:
    engine = get_engine()
    params = dict(sorted_params) or None
    return query_runner.run_query(query_number, params=params, engine=engine)


def run_analytics(
    contract: Callable[..., pd.DataFrame],
    *args: Any,
    **kwargs: Any,
) -> pd.DataFrame:
    """Execute an approved P3 analytics contract with Streamlit data caching."""
    sorted_kwargs = tuple(sorted(kwargs.items()))
    return _cached_contract_call(contract.__name__, args, sorted_kwargs)


def run_numbered_query(query_number: int, **params: Any) -> pd.DataFrame:
    """Execute one numbered P3 query (Q01-Q26) with Streamlit data caching."""
    sorted_params = tuple(sorted(params.items()))
    return _cached_numbered_query(query_number, sorted_params)
