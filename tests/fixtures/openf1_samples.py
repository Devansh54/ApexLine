"""Offline sample OpenF1 2025 payloads for unit tests."""

from __future__ import annotations

SAMPLE_MEETINGS = [
    {
        "meeting_key": 1253,
        "meeting_name": "Pre-Season Testing",
        "meeting_official_name": "FORMULA 1 ARAMCO PRE-SEASON TESTING 2025",
        "location": "Sakhir",
        "country_code": "BRN",
        "country_name": "Bahrain",
        "circuit_short_name": "Sakhir",
        "circuit_type": "Permanent",
        "date_start": "2025-02-26T07:00:00+00:00",
        "date_end": "2025-02-28T16:00:00+00:00",
        "year": 2025,
        "is_cancelled": False,
    },
    {
        "meeting_key": 1254,
        "meeting_name": "Australian Grand Prix",
        "meeting_official_name": "FORMULA 1 LOUIS VUITTON AUSTRALIAN GRAND PRIX 2025",
        "location": "Melbourne",
        "country_code": "AUS",
        "country_name": "Australia",
        "circuit_short_name": "Melbourne",
        "circuit_type": "Temporary - Road",
        "date_start": "2025-03-14T01:30:00+00:00",
        "date_end": "2025-03-16T06:00:00+00:00",
        "year": 2025,
        "is_cancelled": False,
    },
    {
        "meeting_key": 1255,
        "meeting_name": "Chinese Grand Prix",
        "meeting_official_name": "FORMULA 1 HEINEKEN CHINESE GRAND PRIX 2025",
        "location": "Shanghai",
        "country_code": "CHN",
        "country_name": "China",
        "circuit_short_name": "Shanghai",
        "circuit_type": "Permanent",
        "date_start": "2025-03-21T03:30:00+00:00",
        "date_end": "2025-03-23T09:00:00+00:00",
        "year": 2025,
        "is_cancelled": False,
    },
    {
        "meeting_key": 9999,
        "meeting_name": "Cancelled Test GP",
        "meeting_official_name": "CANCELLED GP 2025",
        "location": "Nowhere",
        "country_code": "NWL",
        "country_name": "Nowhere",
        "circuit_short_name": "Nowhere",
        "circuit_type": "Permanent",
        "date_start": "2025-04-01T10:00:00+00:00",
        "date_end": "2025-04-01T12:00:00+00:00",
        "year": 2025,
        "is_cancelled": True,
    },
]

SAMPLE_SESSIONS = [
    {
        "session_key": 9680,
        "meeting_key": 1253,
        "session_name": "Practice 1",
        "session_type": "Practice",
        "country_name": "Bahrain",
        "date_start": "2025-02-26T07:00:00+00:00",
        "date_end": "2025-02-26T16:00:00+00:00",
        "year": 2025,
        "is_cancelled": False,
    },
    {
        "session_key": 9690,
        "meeting_key": 1254,
        "session_name": "Qualifying",
        "session_type": "Qualifying",
        "country_name": "Australia",
        "date_start": "2025-03-15T05:00:00+00:00",
        "date_end": "2025-03-15T06:00:00+00:00",
        "year": 2025,
        "is_cancelled": False,
    },
    {
        "session_key": 9693,
        "meeting_key": 1254,
        "session_name": "Race",
        "session_type": "Race",
        "country_name": "Australia",
        "date_start": "2025-03-16T04:00:00+00:00",
        "date_end": "2025-03-16T06:00:00+00:00",
        "year": 2025,
        "is_cancelled": False,
    },
    {
        "session_key": 9993,
        "meeting_key": 1255,
        "session_name": "Sprint",
        "session_type": "Race",
        "country_name": "China",
        "date_start": "2025-03-22T03:00:00+00:00",
        "date_end": "2025-03-22T04:00:00+00:00",
        "year": 2025,
        "is_cancelled": False,
    },
    {
        "session_key": 9998,
        "meeting_key": 1255,
        "session_name": "Race",
        "session_type": "Race",
        "country_name": "China",
        "date_start": "2025-03-23T07:00:00+00:00",
        "date_end": "2025-03-23T09:00:00+00:00",
        "year": 2025,
        "is_cancelled": False,
    },
    {
        "session_key": 99991,
        "meeting_key": 9999,
        "session_name": "Race",
        "session_type": "Race",
        "country_name": "Nowhere",
        "date_start": "2025-04-01T10:00:00+00:00",
        "date_end": "2025-04-01T12:00:00+00:00",
        "year": 2025,
        "is_cancelled": False,
    },
    {
        "session_key": 99992,
        "meeting_key": 1254,
        "session_name": "Race",
        "session_type": "Race",
        "country_name": "Australia",
        "date_start": "2025-03-17T04:00:00+00:00",
        "date_end": "2025-03-17T06:00:00+00:00",
        "year": 2025,
        "is_cancelled": True,
    },
]

SAMPLE_DRIVERS = [
    {
        "meeting_key": 1254,
        "session_key": 9693,
        "driver_number": 4,
        "full_name": "Lando NORRIS",
        "first_name": "Lando",
        "last_name": "Norris",
        "name_acronym": "NOR",
        "team_name": "McLaren",
        "team_colour": "FF8000",
    }
]

SAMPLE_RESULTS = [
    {
        "meeting_key": 1254,
        "session_key": 9693,
        "driver_number": 4,
        "position": 1,
        "number_of_laps": 57,
        "points": 25.0,
        "dnf": False,
        "dns": False,
        "dsq": False,
        "duration": 6126.304,
        "gap_to_leader": 0,
    }
]

SAMPLE_PIT = [
    {
        "meeting_key": 1254,
        "session_key": 9693,
        "driver_number": 4,
        "lap_number": 2,
        "date": "2025-03-16T04:23:12.761000+00:00",
        "lane_duration": 13.3,
        "stop_duration": None,
        "pit_duration": 13.3,
    }
]

SAMPLE_STINTS = [
    {
        "meeting_key": 1254,
        "session_key": 9693,
        "driver_number": 4,
        "stint_number": 1,
        "compound": "INTERMEDIATE",
        "lap_start": 1,
        "lap_end": 44,
        "tyre_age_at_start": 0,
    }
]

SAMPLE_WEATHER = [
    {
        "meeting_key": 1254,
        "session_key": 9693,
        "date": "2025-03-16T03:07:30.394000+00:00",
        "air_temperature": 15.8,
        "track_temperature": 18.8,
        "humidity": 91.0,
        "rainfall": 1,
    }
]
