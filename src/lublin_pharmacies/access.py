"""How many pharmacies each district has and how much of it lies within walking distance."""

import geopandas as gpd
from shapely.geometry.base import BaseGeometry

KM2 = 1_000_000


def assign_districts(pharmacies: gpd.GeoDataFrame, districts: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Add the district of every pharmacy; points lying on a border go to the nearest district."""
    nearest = gpd.sjoin_nearest(pharmacies, districts[["district", "geometry"]], how="left")
    nearest = nearest[~nearest.index.duplicated()]
    return nearest.drop(columns="index_right")


def service_area(pharmacies: gpd.GeoDataFrame, boundary: gpd.GeoDataFrame, radius_m: float) -> BaseGeometry:
    """Part of the city closer than radius_m (straight line) to any pharmacy."""
    return pharmacies.buffer(radius_m).union_all().intersection(boundary.geometry.union_all())


def covered_share(area: BaseGeometry, service: BaseGeometry) -> float:
    """Share of an area covered by the service area, in percent."""
    return 100 * area.intersection(service).area / area.area


def describe_districts(
    districts: gpd.GeoDataFrame, pharmacies: gpd.GeoDataFrame, service_walk: BaseGeometry, service_reach: BaseGeometry
) -> gpd.GeoDataFrame:
    """One row per district: area, number of pharmacies, density and coverage."""
    counts = assign_districts(pharmacies, districts).groupby("district").size()
    table = districts.copy()
    table["area_km2"] = table.area / KM2
    table["pharmacies"] = table["district"].map(counts).fillna(0).astype(int)
    table["per_km2"] = table["pharmacies"] / table["area_km2"]
    table["covered_walk_pct"] = [covered_share(g, service_walk) for g in table.geometry]
    table["covered_reach_pct"] = [covered_share(g, service_reach) for g in table.geometry]
    return table
