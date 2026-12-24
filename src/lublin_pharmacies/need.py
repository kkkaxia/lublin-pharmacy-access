"""Pharmacy need index: which districts are worst served."""

import geopandas as gpd


def add_need_index(table: gpd.GeoDataFrame, empty_district_count: float = 0.5) -> gpd.GeoDataFrame:
    """Add need = uncovered share of the district / number of its pharmacies.

    A district without a pharmacy is divided by empty_district_count, so with the default 0.5
    a completely uncovered district scores 200, which is the maximum.
    """
    if not 0 < empty_district_count <= 1:
        raise ValueError("empty_district_count must be in (0, 1]")
    table = table.copy()
    count = table["pharmacies"].where(table["pharmacies"] > 0, empty_district_count)
    table["need"] = (100 - table["covered_walk_pct"]) / count
    table["need_rank"] = table["need"].round(6).rank(ascending=False, method="dense").astype(int)
    return table.sort_values(["need", "district"], ascending=[False, True]).reset_index(drop=True)
