"""Draws docs/coverage.gif: the city area near a pharmacy while the radius grows from 0 to 1000 m.

python -m lublin_pharmacies.animation
"""

from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

from . import access, config
from . import style as kz
from .figures import SOURCE
from .pipeline import Analysis, run

OUT = config.ROOT / "docs" / "coverage.gif"
TABLE = config.RESULTS / "coverage_by_radius.csv"
STEP_M = 20
WIDTH, HEIGHT, DPI = 900, 560, 100
NEAR, FAR, NEW = "#aab6e0", "#e6e0d1", kz.SERIES[1]
FIRST, STEP, PAUSE, BACK, LAST = 1300, 80, 1300, 60, 2800  # how long frames stay, in milliseconds


def coverage_by_radius(a: Analysis, step_m: int = STEP_M) -> pd.DataFrame:
    """Share of the city within every radius from 0 to the wider one, each computed from its own circles."""
    city = a.boundary.geometry.union_all()
    radii = range(0, a.settings.reach_m + step_m, step_m)
    shares = [access.covered_share(city, access.service_area(a.pharmacies, a.boundary, r)) for r in radii]
    return pd.DataFrame({"radius_m": radii, "covered_pct": shares})


def _map(fig, a: Analysis, radius: int, with_sites: bool) -> None:
    """The city, the area within the radius and, at the end, the area added by the proposed sites."""
    ax = fig.add_axes((0.015, 0.035, 0.51, 0.81))
    now = access.service_area(a.pharmacies, a.boundary, radius)
    a.boundary.plot(ax=ax, facecolor=FAR, edgecolor="none")
    if with_sites:
        added = access.service_area(a.sites, a.boundary, radius).difference(now)
        gpd.GeoSeries([added], crs=a.boundary.crs).plot(ax=ax, facecolor=NEW, edgecolor="none")
        a.sites.buffer(radius).boundary.plot(ax=ax, color=NEW, linewidth=1.3)  # whole circles, also outside the city
        a.sites.plot(ax=ax, color=kz.INK, markersize=6, edgecolor="none", zorder=4)
    if radius:
        gpd.GeoSeries([now], crs=a.boundary.crs).plot(ax=ax, facecolor=NEAR, edgecolor="none")
    a.boundary.boundary.plot(ax=ax, color=kz.INK, linewidth=1.1)
    a.pharmacies.plot(ax=ax, color=kz.INK, markersize=6, edgecolor="none", zorder=4)
    x0, y0, x1, y1 = a.boundary.total_bounds
    ax.set(xlim=(x0 - 500, x1 + 500), ylim=(y0 - 400, y1 + 400))
    ax.plot([x0, x0 + 2000], [y0 + 200] * 2, color=kz.INK, linewidth=2, solid_capstyle="butt")
    ax.text(x0, y0 + 420, "2 km", fontfamily=kz.MONO, fontsize=9)
    ax.set_axis_off()


def _curve(fig, table: pd.DataFrame, radius: int, a: Analysis, with_sites: bool) -> None:
    """Share of the city against the radius, drawn up to the current one."""
    ax = fig.add_axes((0.6, 0.155, 0.36, 0.42))
    walk, reach = a.settings.walk_m, a.settings.reach_m
    drawn = table if with_sites else table[table["radius_m"] <= radius]
    share = table.set_index("radius_m")["covered_pct"]
    ax.plot(drawn["radius_m"], drawn["covered_pct"], color=kz.SERIES[0], linewidth=2.6)
    for r in (walk, reach):
        if r <= drawn["radius_m"].max():
            ax.plot(r, share[r], "o", color=kz.SERIES[0], markersize=8)
            ax.annotate(f"{share[r]:.1f}%", (r, share[r]), xytext=(-9, 6), textcoords="offset points",
                        ha="right", fontsize=11, fontweight="semibold", color=kz.SERIES[0])  # fmt: skip
    if not with_sites:
        ax.plot(radius, share[radius], "o", color=kz.SERIES[0], markersize=8, clip_on=False)
    ax.set(xlim=(0, reach * 1.03), ylim=(0, 65), xticks=[0, 250, 500, 750, 1000], yticks=[0, 20, 40, 60])
    ax.set_yticklabels(["0", "20", "40", "60%"])
    ax.set_xlabel("straight-line distance to a pharmacy, m")
    ax.grid(axis="y")


def frame(a: Analysis, table: pd.DataFrame, radius: int, with_sites: bool = False) -> Image.Image:
    """One picture: the map on the left, the share and its curve on the right."""
    walk = a.settings.walk_m
    share = table.set_index("radius_m")["covered_pct"]
    fig = plt.figure(figsize=(WIDTH / DPI, HEIGHT / DPI), dpi=DPI)
    fig.text(0.025, 0.915, f"Only {share[walk]:.1f}% of Lublin is within {walk} m of a pharmacy",
             fontsize=17, fontweight="semibold")  # fmt: skip
    fig.text(0.025, 0.868, f"City area by straight-line distance to the nearest of {len(a.pharmacies)} pharmacies",
             fontsize=11, color=kz.MUTED)  # fmt: skip
    _map(fig, a, radius, with_sites)
    if with_sites:
        value, color = a.simulation["after_pct"], NEW
        text = f"of the city within {radius} m\nwith {len(a.sites)} new pharmacies"
    else:
        value, color, text = share[radius], kz.INK, f"of the city within {radius} m\nof a pharmacy"
    fig.text(0.545, 0.69, f"{value:.1f}%", fontsize=40, fontweight="semibold", color=color)
    fig.text(0.745, 0.695, text, fontsize=11.5, linespacing=1.35, color=kz.INK)
    _curve(fig, table, radius, a, with_sites)
    fig.text(0.975, 0.02, SOURCE, fontsize=8.5, color=kz.MUTED, ha="right")
    fig.canvas.draw()
    picture = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB")
    plt.close(fig)
    return picture


def draw(a: Analysis, table: pd.DataFrame, path: Path = OUT) -> list[int]:
    """Save the animation and return how long its frames stay, in milliseconds."""
    walk, reach = a.settings.walk_m, a.settings.reach_m
    at = {r: frame(a, table, r) for r in table["radius_m"]}
    end = frame(a, table, walk, with_sites=True)
    shown = [(at[walk], FIRST)]  # some readers show only the first frame, so it has to say something
    shown += [(picture, PAUSE if r in (walk, reach) else STEP) for r, picture in at.items()]
    shown += [(at[r], BACK) for r in range(reach - 100, walk, -100)] + [(end, LAST)]
    colors = Image.new("RGB", (WIDTH, 2 * HEIGHT))
    colors.paste(at[reach], (0, 0))
    colors.paste(end, (0, HEIGHT))
    palette = colors.quantize(96, dither=Image.Dither.NONE)
    frames = [picture.quantize(palette=palette, dither=Image.Dither.NONE) for picture, _ in shown]
    times = [time for _, time in shown]
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=times, loop=0)
    return times


def main() -> None:
    plt.switch_backend("agg")  # a window on a dense screen would double the size
    kz.use()
    a = run()
    table = coverage_by_radius(a)
    table.round(3).to_csv(TABLE, index=False)
    times = draw(a, table)
    print(f"{OUT.name}: {len(times)} frames, {sum(times) / 1000:.1f} s, {OUT.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
