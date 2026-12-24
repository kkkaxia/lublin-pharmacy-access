"""The whole analysis in one place, so the CLI, the tests and the figures use the same steps."""

from dataclasses import dataclass

import geopandas as gpd
from shapely.geometry.base import BaseGeometry

from . import access, data, need, siting
from .config import Settings


@dataclass
class Analysis:
    boundary: gpd.GeoDataFrame
    pharmacies: gpd.GeoDataFrame
    districts: gpd.GeoDataFrame
    sites: gpd.GeoDataFrame
    service_walk: BaseGeometry
    service_reach: BaseGeometry
    simulation: dict[str, float]
    settings: Settings

    @property
    def city_covered(self) -> tuple[float, float]:
        """Share of the city within walking distance and within the wider radius, in percent."""
        city = self.boundary.geometry.union_all()
        return access.covered_share(city, self.service_walk), access.covered_share(city, self.service_reach)


def run(settings: Settings | None = None) -> Analysis:
    """Load the data and compute coverage, the need index, new sites and the simulation."""
    settings = settings or Settings()
    boundary = data.load_boundary()
    pharmacies = data.load_pharmacies(boundary)
    walk = access.service_area(pharmacies, boundary, settings.walk_m)
    reach = access.service_area(pharmacies, boundary, settings.reach_m)
    districts = access.describe_districts(data.load_districts(), pharmacies, walk, reach)
    districts = need.add_need_index(districts, settings.empty_district_count)
    uncovered = boundary.geometry.union_all().difference(walk)
    scored = siting.score_candidates(
        siting.candidate_grid(uncovered, settings.grid_spacing_m), pharmacies, districts, settings
    )
    sites = siting.choose_sites(scored, settings.n_sites, settings.min_site_distance_m)
    simulation = siting.simulate(pharmacies, sites, boundary, settings.walk_m)
    return Analysis(boundary, pharmacies, districts, sites, walk, reach, simulation, settings)
