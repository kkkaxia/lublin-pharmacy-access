"""Interactive map for GitHub Pages."""

from pathlib import Path

import folium
from folium.plugins import MarkerCluster

from . import style as kz
from .config import GEOGRAPHIC_CRS
from .pipeline import Analysis

STEPS = [(0, "#dfe2ee"), (20, "#a3add2"), (50, "#6474b4"), (100, "#3b4c92"), (160, kz.INK)]


def shade(need: float) -> str:
    """Fill colour of a district for the given need index."""
    return [color for limit, color in STEPS if need >= limit][-1]


def build(a: Analysis, path: Path) -> Path:
    """Save one HTML page with districts, pharmacies and proposed sites."""
    districts = a.districts.to_crs(GEOGRAPHIC_CRS)
    districts = districts.assign(need=districts["need"].round(1), covered=districts["covered_walk_pct"].round(1))
    x0, y0, x1, y1 = districts.total_bounds
    page = folium.Map(tiles="OpenStreetMap", control_scale=True)
    page.fit_bounds([[y0, x0], [y1, x1]])

    folium.GeoJson(
        districts[["district", "pharmacies", "covered", "need", "geometry"]],
        name="Need index",
        style_function=lambda f: {
            "fillColor": shade(f["properties"]["need"]),
            "fillOpacity": 0.62,
            "color": kz.PAPER,
            "weight": 1.5,
        },
        highlight_function=lambda f: {"weight": 3, "color": kz.ACCENT},
        tooltip=folium.GeoJsonTooltip(
            ["district", "pharmacies", "covered", "need"],
            ["District", "Pharmacies", f"Within {a.settings.walk_m} m, %", "Need index"],
        ),
    ).add_to(page)

    cluster = MarkerCluster(name="Pharmacies", disableClusteringAtZoom=14).add_to(page)
    for p in a.pharmacies.to_crs(GEOGRAPHIC_CRS).itertuples():
        folium.CircleMarker(
            (p.geometry.y, p.geometry.x),
            radius=5,
            color=kz.INK,
            weight=1.5,
            fill=True,
            fill_color=kz.PAPER,
            fill_opacity=1,
            tooltip=folium.Tooltip(p.name),
        ).add_to(cluster)

    proposed = folium.FeatureGroup("Proposed sites").add_to(page)
    for s in a.sites.to_crs(GEOGRAPHIC_CRS).itertuples():
        text = f"Site {s.site}, {s.district}: {s.nearest_m / 1000:.1f} km to the nearest pharmacy, score {s.score:.2f}"
        folium.CircleMarker(
            (s.geometry.y, s.geometry.x),
            radius=10,
            color=kz.ACCENT,
            weight=3,
            fill=True,
            fill_color="white",
            fill_opacity=0.9,
            tooltip=folium.Tooltip(text),
        ).add_to(proposed)

    folium.LayerControl(collapsed=False).add_to(page)
    page.get_root().title = "Pharmacy access in Lublin"
    path.parent.mkdir(parents=True, exist_ok=True)
    page.save(path)
    return path
