# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions follow [SemVer](https://semver.org/).

## [1.0.1] - 2026-12-24

### Added

- `docs/coverage.gif`: the area near a pharmacy while the radius grows from 0 to 1000 m, then the five proposed sites.
  `python -m lublin_pharmacies.animation` draws it again.
- `results/coverage_by_radius.csv` with the share of the city for every radius in the animation, and a test that
  computes the shares again.

### Changed

- In the README the animation replaces the 500 m map, and the need index map is linked instead of shown.

## [1.0.0] - 2026-12-24

### Changed

- Ten separate scripts (3387 lines) became one package, `lublin_pharmacies`, with a command line and tests.
- The whole analysis runs from the raw files in one step, so intermediate GeoJSON files are no longer stored.
- Maps and charts are redrawn in one style, with a scale bar and data sources.

### Fixed

- The simulation of new sites now counts only the area inside the city. Buffers used to extend past the
  boundary, which gave a gain of 2.7 percentage points instead of 1.8.
- The interactive map uses OpenStreetMap tiles, because CARTO tiles now require an API key.

### Added

- Regression tests that compare the results with the tables published in May 2026.
- README in English and Polish.

## [0.1.0] - 2026-05-31

- First version: data from OpenStreetMap, statistics by district, buffers of 500 and 1000 m, need index,
  choice of five sites and an interactive map.
