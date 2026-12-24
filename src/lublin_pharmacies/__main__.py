"""Command line: python -m lublin_pharmacies [--walk 500] [--sites 5] [--no-figures]."""

import argparse

from . import config
from .pipeline import Analysis, run


def save_tables(a: Analysis) -> None:
    """Write the district table and the proposed sites to results/."""
    config.RESULTS.mkdir(parents=True, exist_ok=True)
    a.districts.drop(columns="geometry").round(3).to_csv(config.RESULTS / "districts.csv", index=False)
    sites = a.sites.to_crs(config.GEOGRAPHIC_CRS)
    sites = sites.assign(lat=sites.geometry.y.round(5), lon=sites.geometry.x.round(5)).drop(columns="geometry")
    sites.round(5).to_csv(config.RESULTS / "sites.csv", index=False)


def main() -> None:
    parser = argparse.ArgumentParser(prog="lublin_pharmacies", description="Spatial access to pharmacies in Lublin")
    parser.add_argument("--walk", type=int, default=500, metavar="M", help="walking distance in metres")
    parser.add_argument("--sites", type=int, default=5, metavar="N", help="number of sites to propose")
    parser.add_argument("--no-figures", action="store_true", help="only compute and save the tables")
    args = parser.parse_args()

    a = run(config.Settings(walk_m=args.walk, n_sites=args.sites))
    save_tables(a)
    if not args.no_figures:
        from .figures import draw_all
        from .webmap import build

        draw_all(a, config.FIGURES)
        build(a, config.WEB_MAP)

    walk, reach = a.city_covered
    print(f"Pharmacies in the city: {len(a.pharmacies)}")
    print(f"City within {a.settings.walk_m} m: {walk:.1f}%, within {a.settings.reach_m} m: {reach:.1f}%")
    print(f"With {len(a.sites)} new sites: {a.simulation['after_pct']:.1f}% (+{a.simulation['gain_pp']:.1f} pp)")
    for s in a.sites.itertuples():
        distance = s.nearest_m / 1000
        print(f"  site {s.site}: {s.district}, {distance:.1f} km to the nearest pharmacy, score {s.score:.2f}")


if __name__ == "__main__":
    main()
