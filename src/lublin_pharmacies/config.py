"""Paths and parameters of the analysis."""

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
RESULTS = ROOT / "results"
FIGURES = ROOT / "docs" / "figures"
WEB_MAP = ROOT / "docs" / "map" / "index.html"

METRIC_CRS = "EPSG:2180"  # PL-1992, units are metres
GEOGRAPHIC_CRS = "EPSG:4326"


@dataclass(frozen=True)
class Settings:
    """Everything that can be tuned without touching the code."""

    walk_m: int = 500
    reach_m: int = 1000
    empty_district_count: float = 0.5  # stands in for zero pharmacies in the need index
    grid_spacing_m: int = 500
    min_site_distance_m: int = 1500
    n_sites: int = 5
    distance_weight: float = 0.7
    need_weight: float = 0.3
