"""Loading and cleaning of the three input layers."""

from pathlib import Path

import geopandas as gpd

from .config import METRIC_CRS, RAW

# The shapefile published by the city lost some Polish letters ("?" in their place).
DISTRICT_NAMES = {
    "?ródmie?cie": "Śródmieście",
    "Czechów P?n.": "Czechów Płn.",
    "Czechów P?.": "Czechów Płn.",
    "Czuby P?n.": "Czuby Płn.",
    "Dziesi?ta": "Dziesiąta",
    "G?usk": "Głusk",
    "Hajdów - Zad?bie": "Hajdów - Zadębie",
    "Ko?minek": "Kośminek",
    "S?awin": "Sławin",
    "S?awinek": "Sławinek",
    "W?glin P?n.": "Węglin Płn.",
    "W?glin Pd.": "Węglin Pd.",
    "Za Cukrowni?": "Za Cukrownią",
}


def repair_name(name: str) -> str:
    """Return the district name with its Polish letters restored."""
    name = str(name).strip()
    return DISTRICT_NAMES.get(name.replace("\ufffd", "?"), name)


def load_boundary(path: Path = RAW / "lublin_boundary.geojson") -> gpd.GeoDataFrame:
    """City boundary in metres."""
    return gpd.read_file(path)[["geometry"]].to_crs(METRIC_CRS)


def load_districts(path: Path = RAW / "lublin_districts.zip") -> gpd.GeoDataFrame:
    """The 27 districts of Lublin with repaired names, in metres."""
    raw = gpd.read_file(path)
    if raw.crs is None:
        raw = raw.set_crs("EPSG:2179")
    names = raw["nazwa"].map(repair_name)
    broken = names[names.str.contains("[?\ufffd]")]
    if not broken.empty:
        raise ValueError(f"District names still damaged: {sorted(broken)}")
    districts = gpd.GeoDataFrame({"district": names}, geometry=raw.geometry.make_valid(), crs=raw.crs)
    return districts.to_crs(METRIC_CRS)


def load_pharmacies(boundary: gpd.GeoDataFrame, path: Path = RAW / "pharmacies_lublin.geojson") -> gpd.GeoDataFrame:
    """Pharmacies inside the city, one point each (buildings are reduced to a point inside them)."""
    raw = gpd.read_file(path)
    raw = raw[raw.geometry.notna() & ~raw.geometry.is_empty].to_crs(METRIC_CRS)
    points = raw.geometry.representative_point()
    pharmacies = gpd.GeoDataFrame({"name": raw["name"].fillna("unnamed")}, geometry=points, crs=METRIC_CRS)
    inside = pharmacies.within(boundary.geometry.union_all())
    return pharmacies[inside].reset_index(drop=True)
