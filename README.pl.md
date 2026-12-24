<a id="readme-top"></a>

<p align="right"><a href="README.md">English</a> | <b>Polski</b></p>

<img src="docs/banner.png" alt="Mapa Lublina: dzielnice zacieniowane według zapotrzebowania na aptekę, z zaznaczonymi propozycjami lokalizacji" width="100%">

[![CI](https://img.shields.io/github/actions/workflow/status/kkkaxia/lublin-pharmacy-access/ci.yml?style=for-the-badge&label=testy&color=1e2648)](https://github.com/kkkaxia/lublin-pharmacy-access/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10+-1e2648?style=for-the-badge)

# Dostęp do aptek w Lublinie

W Lublinie działa 136 aptek, ale tylko 32% powierzchni miasta leży w promieniu 500 m od którejś z nich. Projekt mierzy
dostęp w każdej z 27 dzielnic, porządkuje dzielnice według zapotrzebowania i wskazuje miejsca na pięć nowych aptek.

**[Otwórz mapę interaktywną](https://kkkaxia.github.io/lublin-pharmacy-access/map/)** | [Wyniki](#wyniki) |
[Metoda](#metoda) | [Uruchomienie](#uruchomienie) | [Dane](#dane)

<img src="docs/coverage.gif" alt="Animowana mapa Lublina: koła wokół 136 aptek rosną od 0 do 1000 m. Przy promieniu 500 m obejmują 31,7% miasta, a przy 1000 m 56,4%. Z pięcioma nowymi aptekami udział przy 500 m wynosi 33,5%" width="100%">

## Wyniki

| | |
|---|---|
| Powierzchnia miasta do 500 m od apteki | 31,7% |
| Powierzchnia miasta do 1000 m | 56,4% |
| Dzielnice bez apteki | Hajdów - Zadębie, Szerokie, Węglin Płn. |
| Powierzchnia do 500 m po otwarciu pięciu nowych aptek | 33,5% (+1,8 punktu procentowego) |

Pięć kół o promieniu 500 m pokrywa najwyżej 2,7% miasta, a proponowane miejsca leżą blisko jego granicy, więc część tej
powierzchni wypada poza Lublin. Model nie wie, gdzie mieszkają ludzie, i to jest jego główne ograniczenie.

<p align="center">
  <img src="docs/figures/need_ranking.png" alt="Dziesięć dzielnic o najwyższym wskaźniku zapotrzebowania" width="80%">
</p>

Wskaźnik dla wszystkich 27 dzielnic pokazuje [osobna mapa](docs/figures/need_index.png), na której zaznaczono też pięć
proponowanych miejsc.

| Miejsce | Dzielnica | Najbliższa apteka dziś | Ocena |
|---:|---|---:|---:|
| 1 | Hajdów - Zadębie | 4,3 km | 0,95 |
| 2 | Hajdów - Zadębie | 3,5 km | 0,82 |
| 3 | Ponikwoda | 4,7 km | 0,73 |
| 4 | Szerokie | 2,7 km | 0,71 |
| 5 | Abramowice | 3,7 km | 0,70 |

Pełne tabele: [districts.csv](results/districts.csv), [sites.csv](results/sites.csv).

## Metoda

1. **Pokrycie.** Koła o promieniu 500 m i 1000 m wokół każdej apteki są łączone i przycinane do granic miasta.
2. **Wskaźnik zapotrzebowania.** Niepokryta część dzielnicy (w %) jest dzielona przez liczbę jej aptek. Gdy dzielnica
   nie ma żadnej, dzielnikiem jest 0,5, więc wskaźnik może dojść do 200.
3. **Kandydaci.** Siatka co 500 m pokrywa obszar, z którego do apteki jest dalej niż 500 m. Każdy punkt dostaje ocenę:
   70% za odległość od najbliższej apteki i 30% za wskaźnik zapotrzebowania dzielnicy.
4. **Wybór.** Najlepsze punkty są wybierane po kolei, a każdy musi leżeć co najmniej 1500 m od już wybranych.
5. **Symulacja.** Pokrycie jest liczone jeszcze raz, razem z nowymi miejscami.

Wszystkie parametry są w pliku [`config.py`](src/lublin_pharmacies/config.py).

## Uruchomienie

```bash
git clone https://github.com/kkkaxia/lublin-pharmacy-access.git
cd lublin-pharmacy-access
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
python -m lublin_pharmacies
```

Polecenie w kilka sekund odtwarza tabele, wykresy i mapę interaktywną. Opcja `--walk 800` zmienia odległość dojścia,
a `--sites 10` liczbę proponowanych miejsc. Animację tworzy osobne polecenie, `python -m lublin_pharmacies.animation`.

Testy: `pip install -e ".[dev]" && pytest`. Sprawdzają też, czy wyniki zgadzają się z pierwszą wersją projektu.

## Dane

| Warstwa | Źródło | Licencja |
|---|---|---|
| Apteki, granica miasta | [OpenStreetMap](https://www.openstreetmap.org/copyright), maj 2026 | ODbL |
| Granice dzielnic | [dane przestrzenne miasta Lublin](https://gis.lublin.eu) | dane otwarte |

`python -m lublin_pharmacies.download` pobiera aktualny stan obu źródeł (wymaga `pip install -e ".[download]"`). Podane
wyżej liczby wtedy się zmienią.

## Struktura

```text
src/lublin_pharmacies/
  data.py       wczytanie i czyszczenie trzech warstw
  access.py     apteki i pokrycie według dzielnic
  need.py       wskaźnik zapotrzebowania
  siting.py     siatka kandydatów, ocena, wybór miejsc, symulacja
  pipeline.py   wszystkie kroki po kolei
  figures.py, webmap.py, animation.py, style.py
data/raw/       dane wejściowe
results/        tabele
tests/          testy jednostkowe i porównanie z pierwotnymi wynikami
```

## Ograniczenia

- Odległości są liczone w linii prostej, więc rzeczywiste trasy piesze są dłuższe.
- Każdy metr kwadratowy liczy się tak samo. Dane o ludności pokazałyby, ile osób zyska dostęp do apteki.
- W OpenStreetMap może brakować części aptek, a niektóre z nich mogą już nie działać.
- Wagi 70/30 i wartość 0,5 dla dzielnic bez aptek są założeniami, nie wynikają z danych.

## O projekcie

Pierwsza wersja powstała w maju 2026 jako projekt w parze na Politechnice Lubelskiej. Moja część to wskaźnik
zapotrzebowania, wybór lokalizacji i symulacja. W grudniu 2026 cały kod został uporządkowany. Pełna historia jest
w [commitach](https://github.com/kkkaxia/lublin-pharmacy-access/commits/main) i w pliku [CHANGELOG](CHANGELOG.md).

Kontakt: [mail@kkkaxia.com](mailto:mail@kkkaxia.com), [LinkedIn](https://www.linkedin.com/in/kateryna-zinchuk-951a0134a)

<p align="right">(<a href="#readme-top">powrót na górę</a>)</p>
