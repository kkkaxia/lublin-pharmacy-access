"""The refactored code must give the numbers published with the original project in May 2026."""

from pathlib import Path

import pandas as pd
import pytest

from lublin_pharmacies.pipeline import run

ORIGINAL = Path(__file__).parent / "data"


@pytest.fixture(scope="module")
def analysis():
    return run()


def test_city_totals(analysis):
    assert len(analysis.pharmacies) == 136
    assert len(analysis.districts) == 27
    assert analysis.city_covered == pytest.approx((31.71, 56.41), abs=0.01)


def test_need_index_matches_the_original_table(analysis):
    old = pd.read_csv(ORIGINAL / "original_need_index.csv").set_index("district_name")
    new = analysis.districts.set_index("district").loc[old.index]
    assert (new["pharmacies"] == old["pharmacies_count"]).all()
    assert (new["need"] - old["PNI"]).abs().max() < 0.02
    assert (new["covered_walk_pct"] - old["covered_500m_percent"]).abs().max() < 0.01


def test_sites_match_the_original_choice(analysis):
    old = pd.read_csv(ORIGINAL / "original_sites.csv")
    assert analysis.sites["district"].tolist() == old["district_name"].tolist()
    assert analysis.sites["nearest_m"].tolist() == pytest.approx(old["nearest_pharmacy_m"].tolist(), abs=0.5)
    assert analysis.sites["score"].tolist() == pytest.approx(old["score"].tolist(), abs=1e-4)


def test_simulation_counts_only_the_city_area(analysis):
    assert analysis.simulation["before_pct"] == pytest.approx(analysis.city_covered[0])
    assert analysis.simulation["gain_pp"] == pytest.approx(1.81, abs=0.01)
