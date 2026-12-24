"""Refresh the raw data. Needs the "download" extra and an internet connection.

    python -m lublin_pharmacies.download

The published numbers come from the files stored in data/raw (state of OpenStreetMap in May 2026),
so a refresh will change them.
"""

from urllib.request import urlretrieve

from .config import RAW

PLACE = "Lublin, województwo lubelskie, Poland"
DISTRICTS_URL = "https://gis.lublin.eu/api/shp/administracja/dzielnice_granice"


def main() -> None:
    import osmnx as ox

    RAW.mkdir(parents=True, exist_ok=True)
    ox.geocoder.geocode_to_gdf(PLACE)[["geometry"]].to_file(RAW / "lublin_boundary.geojson", driver="GeoJSON")
    found = ox.features.features_from_place(PLACE, tags={"amenity": "pharmacy"}).reset_index()
    found[["name", "geometry"]].to_file(RAW / "pharmacies_lublin.geojson", driver="GeoJSON")
    urlretrieve(DISTRICTS_URL, RAW / "lublin_districts.zip")
    print(f"Saved boundary, {len(found)} pharmacies and districts to {RAW}")


if __name__ == "__main__":
    main()
