"""Each step on small geometries whose answers are known by hand."""

import geopandas as gpd
import pytest
from shapely.geometry import MultiPolygon, Point, box

from lublin_pharmacies import access, data, need, siting
from lublin_pharmacies.config import METRIC_CRS, Settings


@pytest.fixture
def town():
    """Two districts of 2 x 2 km side by side, one pharmacy in the middle of the left one."""
    districts = gpd.GeoDataFrame(
        {"district": ["left", "right"]}, geometry=[box(0, 0, 2000, 2000), box(2000, 0, 4000, 2000)], crs=METRIC_CRS
    )
    boundary = gpd.GeoDataFrame(geometry=[box(0, 0, 4000, 2000)], crs=METRIC_CRS)
    pharmacies = gpd.GeoDataFrame({"name": ["a"]}, geometry=[Point(1000, 1000)], crs=METRIC_CRS)
    return districts, boundary, pharmacies


def test_repair_name_restores_polish_letters():
    assert data.repair_name("W?glin P?n.") == "Węglin Płn."
    assert data.repair_name(" ?ródmie?cie ") == "Śródmieście"
    assert data.repair_name("Bronowice") == "Bronowice"


def test_service_area_is_clipped_to_the_city(town):
    _, boundary, _ = town
    corner = gpd.GeoDataFrame(geometry=[Point(0, 0)], crs=METRIC_CRS)
    area = access.service_area(corner, boundary, 1000).area
    assert area == pytest.approx(3.1416e6 / 4, rel=0.01)


def test_describe_districts_counts_and_coverage(town):
    districts, boundary, pharmacies = town
    walk = access.service_area(pharmacies, boundary, 500)
    table = access.describe_districts(districts, pharmacies, walk, walk).set_index("district")
    assert table["pharmacies"].to_dict() == {"left": 1, "right": 0}
    assert table.loc["left", "area_km2"] == pytest.approx(4)
    assert table.loc["left", "covered_walk_pct"] == pytest.approx(19.6, abs=0.2)
    assert table.loc["right", "covered_walk_pct"] == 0


def test_need_index_is_highest_where_nothing_is_covered(town):
    districts, boundary, pharmacies = town
    walk = access.service_area(pharmacies, boundary, 500)
    table = need.add_need_index(access.describe_districts(districts, pharmacies, walk, walk))
    assert table.loc[0, "district"] == "right"
    assert table.loc[0, "need"] == pytest.approx(200)
    with pytest.raises(ValueError):
        need.add_need_index(table, empty_district_count=0)


def test_candidate_grid_stays_inside_every_part():
    area = MultiPolygon([box(0, 0, 1000, 1000), box(5000, 5000, 5400, 5400)])
    grid = siting.candidate_grid(area, 250)
    assert len(grid) > 0
    assert all(area.contains(p) for p in grid)


def test_chosen_sites_keep_their_distance(town):
    districts, boundary, pharmacies = town
    walk = access.service_area(pharmacies, boundary, 500)
    table = need.add_need_index(access.describe_districts(districts, pharmacies, walk, walk))
    free = boundary.geometry.union_all().difference(walk)
    scored = siting.score_candidates(siting.candidate_grid(free, 200), pharmacies, table, Settings())
    sites = siting.choose_sites(scored, 3, 900)
    assert sites["site"].tolist() == [1, 2, 3]
    points = list(sites.geometry)
    assert min(a.distance(b) for i, a in enumerate(points) for b in points[i + 1 :]) >= 900
    result = siting.simulate(pharmacies, sites, boundary, 500)
    assert result["gain_pp"] > 0
    assert result["after_pct"] <= 100
