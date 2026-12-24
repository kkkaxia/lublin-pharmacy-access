"""Choice of locations for new pharmacies and a check of what they would change."""

import geopandas as gpd
import numpy as np
from shapely import points
from shapely.geometry.base import BaseGeometry

from .access import covered_share, service_area
from .config import Settings


def candidate_grid(area: BaseGeometry, spacing_m: float) -> gpd.GeoSeries:
    """Regular grid of points inside every part of the area."""
    parts = getattr(area, "geoms", [area])
    found = []
    for part in parts:
        x0, y0, x1, y1 = part.bounds
        xs, ys = np.meshgrid(np.arange(x0, x1, spacing_m), np.arange(y0, y1, spacing_m), indexing="ij")
        grid = points(xs.ravel(), ys.ravel())
        found.extend(p for p in grid if part.contains(p))
    return gpd.GeoSeries(found)


def score_candidates(
    candidates: gpd.GeoSeries, pharmacies: gpd.GeoDataFrame, table: gpd.GeoDataFrame, settings: Settings
) -> gpd.GeoDataFrame:
    """Score = distance_weight * distance + need_weight * need, both scaled by their maximum."""
    grid = gpd.GeoDataFrame(geometry=candidates.values, crs=pharmacies.crs)
    grid["nearest_m"] = grid.distance(pharmacies.geometry.union_all())
    grid = gpd.sjoin(grid, table[["district", "need", "geometry"]], predicate="within").drop(columns="index_right")
    grid["score"] = (
        settings.distance_weight * grid["nearest_m"] / grid["nearest_m"].max()
        + settings.need_weight * grid["need"] / grid["need"].max()
    )
    return grid.sort_values("score", ascending=False)


def choose_sites(scored: gpd.GeoDataFrame, n_sites: int, min_distance_m: float) -> gpd.GeoDataFrame:
    """Best candidates taken greedily, each at least min_distance_m away from those already chosen."""
    chosen: list[int] = []
    for index, row in scored.iterrows():
        if all(row.geometry.distance(scored.geometry[i]) >= min_distance_m for i in chosen):
            chosen.append(index)
        if len(chosen) == n_sites:
            break
    sites = scored.loc[chosen].reset_index(drop=True)
    sites.insert(0, "site", range(1, len(sites) + 1))
    return sites


def simulate(
    pharmacies: gpd.GeoDataFrame, sites: gpd.GeoDataFrame, boundary: gpd.GeoDataFrame, radius_m: float
) -> dict[str, float]:
    """City coverage before and after opening the chosen sites, in percent of the city area."""
    city = boundary.geometry.union_all()
    both = gpd.GeoDataFrame(geometry=[*pharmacies.geometry, *sites.geometry], crs=pharmacies.crs)
    before = covered_share(city, service_area(pharmacies, boundary, radius_m))
    after = covered_share(city, service_area(both, boundary, radius_m))
    return {"before_pct": before, "after_pct": after, "gain_pp": after - before}
