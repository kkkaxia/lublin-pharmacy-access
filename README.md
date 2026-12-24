<a id="readme-top"></a>

<p align="right"><b>English</b> | <a href="README.pl.md">Polski</a></p>

<img src="docs/banner.png" alt="Map of Lublin: districts shaded by the need for a pharmacy, with proposed sites marked" width="100%">

[![CI](https://img.shields.io/github/actions/workflow/status/kkkaxia/lublin-pharmacy-access/ci.yml?style=for-the-badge&label=tests&color=1e2648)](https://github.com/kkkaxia/lublin-pharmacy-access/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10+-1e2648?style=for-the-badge)

# Pharmacy access in Lublin

Lublin has 136 pharmacies, but only 32% of its area lies within 500 m of one. This project measures access in each of
the 27 districts, ranks the districts by need and proposes sites for five new pharmacies.

**[Open the interactive map](https://kkkaxia.github.io/lublin-pharmacy-access/map/)** | [Results](#results) |
[Method](#method) | [Run it](#run-it) | [Data](#data)

<img src="docs/coverage.gif" alt="Animated map of Lublin: circles around 136 pharmacies grow from 0 to 1000 m. They cover 31.7% of the city at 500 m and 56.4% at 1000 m. With five new pharmacies the share at 500 m is 33.5%" width="100%">

## Results

| | |
|---|---|
| City area within 500 m of a pharmacy | 31.7% |
| City area within 1000 m | 56.4% |
| Districts without any pharmacy | Hajdów - Zadębie, Szerokie, Węglin Płn. |
| Area within 500 m after opening five new sites | 33.5% (+1.8 percentage points) |

Five circles of 500 m cover at most 2.7% of the city, and the proposed sites lie near its boundary, so part of that area
falls outside Lublin. The model does not know where people live, which is its main limitation.

<p align="center">
  <img src="docs/figures/need_ranking.png" alt="Ten districts with the highest need index" width="80%">
</p>

The need index of all 27 districts is on [a separate map](docs/figures/need_index.png), together with the five sites.

| Site | District | Nearest pharmacy now | Score |
|---:|---|---:|---:|
| 1 | Hajdów - Zadębie | 4.3 km | 0.95 |
| 2 | Hajdów - Zadębie | 3.5 km | 0.82 |
| 3 | Ponikwoda | 4.7 km | 0.73 |
| 4 | Szerokie | 2.7 km | 0.71 |
| 5 | Abramowice | 3.7 km | 0.70 |

Full tables: [districts.csv](results/districts.csv), [sites.csv](results/sites.csv).

## Method

1. **Coverage.** Circles of 500 m and 1000 m around every pharmacy are merged and clipped to the city boundary.
2. **Need index.** The uncovered share of a district (in %) is divided by its number of pharmacies. A district with
   none is divided by 0.5, so the index can reach 200.
3. **Candidate sites.** A 500 m grid covers the area with no pharmacy within walking distance. Each point gets a score:
   70% for the distance to the nearest pharmacy and 30% for the need index of its district.
4. **Choice.** The best points are taken one by one, and each has to be at least 1500 m from those already chosen.
5. **Simulation.** Coverage is computed again with the new sites included.

All parameters are in [`config.py`](src/lublin_pharmacies/config.py).

## Run it

```bash
git clone https://github.com/kkkaxia/lublin-pharmacy-access.git
cd lublin-pharmacy-access
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
python -m lublin_pharmacies
```

The command rebuilds the tables, figures and the interactive map in a few seconds. Options: `--walk 800` changes the
walking distance, `--sites 10` the number of proposed sites. The animation has its own command,
`python -m lublin_pharmacies.animation`.

Tests: `pip install -e ".[dev]" && pytest`. They also check that the results agree with the first version of the project.

## Data

| Layer | Source | Licence |
|---|---|---|
| Pharmacies, city boundary | [OpenStreetMap](https://www.openstreetmap.org/copyright), May 2026 | ODbL |
| District boundaries | [City of Lublin spatial data](https://gis.lublin.eu) | open data |

`python -m lublin_pharmacies.download` fetches the current state of both sources (needs `pip install -e ".[download]"`).
The numbers above will then change.

## Structure

```text
src/lublin_pharmacies/
  data.py       loads and cleans the three layers
  access.py     pharmacies and coverage by district
  need.py       need index
  siting.py     candidate grid, scoring, choice of sites, simulation
  pipeline.py   runs all steps
  figures.py, webmap.py, animation.py, style.py
data/raw/       input files
results/        tables
tests/          unit tests and comparison with the original results
```

## Limitations

- Distances are straight lines, so real walking routes are longer.
- Every square metre counts the same. Adding population data would show how many people gain access.
- OpenStreetMap may lack some pharmacies or contain closed ones.
- The weights 70/30 and the value 0.5 for empty districts are assumptions, not estimates.

## About

The first version was a pair project at Lublin University of Technology in May 2026. My part was the need index, the
choice of sites and the simulation. The whole code was refactored in December 2026. The full history is in the
[commits](https://github.com/kkkaxia/lublin-pharmacy-access/commits/main) and the [changelog](CHANGELOG.md).

Contact: [mail@kkkaxia.com](mailto:mail@kkkaxia.com), [LinkedIn](https://www.linkedin.com/in/kateryna-zinchuk-951a0134a)

<p align="right">(<a href="#readme-top">back to top</a>)</p>
