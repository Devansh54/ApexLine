"""Analytics data access adapter for the ApexLine dashboard."""

from collections.abc import Callable
from typing import Any

import pandas as pd

from app.data_access.database import get_engine
from src.analytics import contracts


def run_analytics(
    contract: Callable[..., pd.DataFrame],
    *args: Any,
    **kwargs: Any,
) -> pd.DataFrame:
    """
    Execute an existing P3 analytics contract using
    the cached PostgreSQL engine.
    """
    engine = get_engine()
    return contract(*args, engine=engine, **kwargs)


# Available P3 analytics contracts:
# 
# Season Dashboard:
#   contracts.get_season_summary()
#   contracts.get_season_winners()
#
# Race Explorer:
#   contracts.get_race_selector()
#   contracts.get_race_classification()
#   contracts.get_race_pit_stops()
#   contracts.get_race_weather()
#   contracts.get_race_tyre_stints()
#
# Driver Profile:
#   contracts.get_driver_selector()
#   contracts.get_driver_kpis()
#   contracts.get_driver_race_history()
#
# Team Comparison:
#   contracts.get_team_comparison()
#
# Pit Wall Leaderboards:
#   contracts.get_fastest_stationary_stops()
#   contracts.get_longest_valid_stints()
#   contracts.get_pit_stops_per_race()