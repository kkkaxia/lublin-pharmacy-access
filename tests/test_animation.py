"""The shares written on the frames of docs/coverage.gif."""

import matplotlib.pyplot as plt
import pandas as pd
import pytest

from lublin_pharmacies import animation
from lublin_pharmacies.pipeline import run


@pytest.fixture(scope="module")
def a():
    return run()


def test_shares_agree_with_the_saved_table_and_the_readme(a):
    now = animation.coverage_by_radius(a).set_index("radius_m")["covered_pct"]
    saved = pd.read_csv(animation.TABLE).set_index("radius_m")["covered_pct"]
    assert now.index.equals(saved.index)
    assert now.tolist() == pytest.approx(saved.tolist(), abs=0.001)
    assert (now[500], now[1000]) == pytest.approx(a.city_covered)
    assert [f"{share:.1f}" for share in (now[500], now[1000], a.simulation["after_pct"])] == ["31.7", "56.4", "33.5"]
    assert now[0] == 0
    assert now.is_monotonic_increasing


def test_last_frame_has_the_size_of_the_animation(a):
    plt.switch_backend("agg")
    picture = animation.frame(a, animation.coverage_by_radius(a), 500, with_sites=True)
    assert picture.size == (animation.WIDTH, animation.HEIGHT)
