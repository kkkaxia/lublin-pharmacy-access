"""Static maps and charts for the README."""

from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt

from . import style as kz
from .config import ROOT
from .pipeline import Analysis

SOURCE = "Data: OpenStreetMap contributors (ODbL), City of Lublin open data"


def _finish_map(ax, a: Analysis, margin: float = 900) -> None:
    """Frame the map and show the whole city."""
    x0, y0, x1, y1 = a.boundary.total_bounds
    ax.set_xlim(x0 - margin, x1 + margin)
    ax.set_ylim(y0 - margin, y1 + margin)
    kz.frame(ax)


def _credit(ax, a: Analysis) -> None:
    """Scale bar and data source under the map."""
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    x, y = x0 + 0.04 * (x1 - x0), y0 + 0.045 * (y1 - y0)
    ax.plot([x, x + 2000], [y, y], color=kz.INK, linewidth=2, solid_capstyle="butt")
    ax.text(x, y + 0.012 * (y1 - y0), "2 km", fontfamily=kz.MONO, fontsize=9, color=kz.INK)
    ax.annotate(
        SOURCE,
        xy=(1, 0),
        xycoords="axes fraction",
        xytext=(0, -8),
        textcoords="offset points",
        ha="right",
        va="top",
        fontsize=8.5,
        color=kz.MUTED,
        annotation_clip=False,
    )


def coverage_map(a: Analysis, path: Path) -> Path:
    """Where a pharmacy is within walking distance and where it is not."""
    fig, ax = plt.subplots(figsize=kz.SQUARE)
    a.boundary.plot(ax=ax, facecolor="#e6e0d1", edgecolor="none")
    gpd.GeoSeries([a.service_walk], crs=a.boundary.crs).plot(ax=ax, facecolor="#aab6e0", edgecolor="none")
    a.districts.boundary.plot(ax=ax, color=kz.PAPER, linewidth=1.2)
    a.boundary.boundary.plot(ax=ax, color=kz.INK, linewidth=1.2)
    a.pharmacies.plot(ax=ax, color=kz.INK, markersize=11, edgecolor=kz.PAPER, linewidth=0.5, zorder=4)
    _finish_map(ax, a)
    share = a.city_covered[0]
    ax.set_title(
        f"{share:.1f}% of the city is within {a.settings.walk_m} m of a pharmacy",
        loc="left",
        fontsize=15,
        fontweight="semibold",
        pad=14,
    )
    handles = [
        plt.Line2D([], [], marker="s", linestyle="none", markersize=11, color="#aab6e0"),
        plt.Line2D([], [], marker="s", linestyle="none", markersize=11, color="#e6e0d1"),
        plt.Line2D([], [], marker="o", linestyle="none", markersize=5, color=kz.INK),
    ]
    ax.legend(handles, [f"within {a.settings.walk_m} m", "farther away", "pharmacy"], loc="lower right", fontsize=10)
    _credit(ax, a)
    return kz.save(fig, path)


def _draw_need(ax, a: Analysis, side: float = 1300, size: float = 9, with_score: bool = True) -> None:
    """Districts shaded by need, pharmacies as dots, proposed sites as annotation boxes."""
    east = a.boundary.total_bounds[2]
    a.districts.plot(ax=ax, column="need", cmap=kz.SEQUENTIAL, vmin=0, vmax=200, edgecolor=kz.PAPER, linewidth=1.4)
    a.pharmacies.plot(ax=ax, color=kz.PAPER, markersize=9, edgecolor=kz.INK, linewidth=0.6, zorder=4)
    labelled = []
    for site in a.sites.itertuples():
        x, y = site.geometry.x, site.geometry.y
        crowded = any(abs(x - px) < 3.5 * side and abs(y - py) < side for px, py in labelled)
        ax.plot(x, y, marker="+", markersize=size, markeredgewidth=size / 4.5, color=kz.ACCENT, zorder=7)
        kz.box(
            ax,
            x - side / 2,
            y - side / 2,
            side,
            side,
            f"site {site.site}  {site.score:.2f}" if with_score else f"site {site.site}",
            label_side="bottom" if crowded else "top",
            align="right" if east - x < side else "left",
            size=size,
        )
        labelled.append((x, y))


def need_map(a: Analysis, path: Path) -> Path:
    """Need index by district with the proposed sites."""
    fig, ax = plt.subplots(figsize=kz.SQUARE)
    _draw_need(ax, a)
    _finish_map(ax, a)
    ax.set_title("Need index and five proposed pharmacy sites", loc="left", fontsize=15, fontweight="semibold", pad=14)
    bar = fig.colorbar(
        plt.cm.ScalarMappable(norm=plt.Normalize(0, 200), cmap=kz.SEQUENTIAL),
        ax=ax,
        orientation="horizontal",
        fraction=0.03,
        pad=0.06,
        aspect=40,
        shrink=0.78,
    )
    bar.outline.set_visible(False)
    bar.set_ticks([0, 50, 100, 150, 200])
    bar.ax.tick_params(labelsize=9.5, colors=kz.MUTED)
    bar.set_label(
        "uncovered share of the district (%) divided by its number of pharmacies", fontsize=9.5, color=kz.MUTED
    )
    _credit(ax, a)
    return kz.save(fig, path)


def banner_map(a: Analysis, path: Path, height_m: float = 11_500) -> Path:
    """The same map without any frame, cropped to the north of the city for the README banner."""
    fig = plt.figure(figsize=(14, 8))
    ax = fig.add_axes((0, 0, 1, 1))
    _draw_need(ax, a, size=20, with_score=False)
    _, _, x1, y1 = a.boundary.total_bounds
    ax.set_xlim(x1 + 1100 - height_m * 14 / 8, x1 + 1100)
    ax.set_ylim(y1 + 1000 - height_m, y1 + 1000)
    ax.axis("off")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, pad_inches=0)
    plt.close(fig)
    return path


def need_ranking(a: Analysis, path: Path, top: int = 10) -> Path:
    """The districts with the highest need index."""
    rows = a.districts.head(top)
    labels = rows["district"] + "  (" + rows["pharmacies"].astype(str) + ")"
    marked = labels[rows["pharmacies"] == 0]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    kz.hbar(ax, labels, rows["need"], highlight=marked)
    kz.title(
        ax,
        "Three districts have no pharmacy at all",
        "Need index, ten highest values. Number of pharmacies in brackets.",
    )
    return kz.save(fig, path)


def draw_all(a: Analysis, folder: Path) -> list[Path]:
    """Save every figure used in the README."""
    kz.use()
    folder.mkdir(parents=True, exist_ok=True)
    return [
        coverage_map(a, folder / "coverage_500m.png"),
        need_map(a, folder / "need_index.png"),
        need_ranking(a, folder / "need_ranking.png"),
        banner_map(a, ROOT / "build" / "banner_map.png"),
    ]
