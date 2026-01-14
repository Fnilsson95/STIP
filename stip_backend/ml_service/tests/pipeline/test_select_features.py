import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime
from pathlib import Path

from api.management.commands import select_features


# ----------------------------------------------------------------------
# get_season tests
# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    "date_str, expected",
    [
        ("2025-01-15", 0),  # winter
        ("2025-04-10", 1),  # spring
        ("2025-07-20", 2),  # summer
        ("2025-10-05", 3),  # autumn
    ]
)
def test_get_season(date_str, expected):
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    assert select_features.get_season(dt) == expected


# ----------------------------------------------------------------------
# build_paths_from_date tests
# ----------------------------------------------------------------------
def test_build_paths_from_date():
    service_date = "2025-01-01"
    
    in_path, out_path = select_features.build_paths_from_date(service_date)
    
    # Just verify the filename and structure, not the full path
    assert in_path.name == "bus_data_with_delays_2025-01-01.csv"
    assert out_path.name == "bus_data_feature_selected_2025-01-01.csv"
    assert "output" in str(in_path)
    assert "output" in str(out_path)


# ----------------------------------------------------------------------
# route_short_name fallback
# ----------------------------------------------------------------------
@patch("api.management.commands.select_features.pd.read_csv")
@patch("api.management.commands.select_features.pd.DataFrame.to_csv")
def test_transform_csv_missing_route_short_name(mock_to_csv, mock_read_csv):
    import pandas as pd
    df = pd.DataFrame({
        "final_delay": [10],
        "departure_time": ["12:00:00"],
        "direction_id": [0],
        "route_id": ["123"],
        "route_type": [3],
        "stop_sequence": [1]
    })
    
    # Mock read_csv to return an iterator (since the code uses chunksize)
    mock_read_csv.return_value = iter([df])
    
    # We need to capture what DataFrame.to_csv is called on
    # The DataFrame itself calls to_csv, so we need to check the instance
    original_to_csv = pd.DataFrame.to_csv
    captured_df = None
    
    def capture_to_csv(self, *args, **kwargs):
        nonlocal captured_df
        captured_df = self.copy()
        return None
    
    with patch.object(pd.DataFrame, 'to_csv', capture_to_csv):
        select_features.transform_csv("/in.csv", "/out.csv", "2025-01-01")
    
    # Verify line_name column exists and is None
    assert captured_df is not None
    assert "line_name" in captured_df.columns
    assert captured_df["line_name"].iloc[0] is None
