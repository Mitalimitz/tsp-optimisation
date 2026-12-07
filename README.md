# TSP Optimisation: Simulated Annealing vs Genetic Algorithm

Portfolio project for **UFCEL1-15-M AI for Search and Optimisation**.

The Travelling Salesman Problem (TSP) asks for the shortest closed route that visits every city exactly once and returns to the start. This solves a 50-city TSP (`cities.csv`) and compares:

- **Stage 1 – Simulated Annealing (SA):** single-solution search using 2-opt moves
- **Stage 2 – Genetic Algorithm (GA):** population-based search with tournament selection, ordered crossover (OX), 2-opt mutation and elitism
- **Baseline – Hill Climber (HC):** simple local search, used to show why SA was chosen

All algorithms use the same stopping criterion: **20,000 route evaluations**.

## Repository structure

```
tsp.ipynb            Main notebook: step-by-step implementation, experiments and charts
src/tsp.py           The notebook's functions collected into one Python file (runs on its own)
tests/test_tsp.py    Tests for distances, route length, operators and algorithms
setup.cfg            Style settings (PEP8 line length 99)
cities.csv           50 cities with X and Y coordinates
results.csv          All 450 runs (3 algorithms x 5 sizes x 30 seeds)
summary.csv          Best, mean, std and runtime per algorithm and size
stats.csv            Mann-Whitney U and Welch t-test: SA vs GA per size
tuning.csv           Hyperparameter tuning results
operators.csv        GA operator comparison (OX/PMX x 2-opt/swap)
best_route_SA_50.csv Best route found for 50 cities (city order)
*.png                Convergence, boxplot and scalability charts
```

## Setup

Requires Python 3.9+.

```
pip install -r requirements.txt
```

## Usage

**Notebook:** open `tsp.ipynb` in Jupyter and choose *Kernel → Restart Kernel and Run All Cells* (about 3–4 minutes). It reproduces all results, tables and charts.

**Command line:** from the project folder run

```
python src/tsp.py
```

This loads `cities.csv`, runs Simulated Annealing, prints the total distance of the best route and saves the route order to `best_route.csv`.

**Tests:**

```
python -m pytest tests
```

## Method

- **Representation:** a route is a list of city indices (a permutation); its length includes the return to the start.
- **Tuning:** SA start temperature and cooling rate, and GA population size and mutation rate, were tested with 5 runs each. Chosen: SA `start_temp=10, cooling=0.999`; GA `pop_size=50, generations=400, mutation_rate=0.5`.
- **Experiments:** each algorithm was run 30 times (seeds 1–30) on the first 10, 20, 30, 40 and 50 cities, all starting from the same random route for each seed.
- **Statistics:** Mann-Whitney U test as the main test (non-parametric, as the results contain outliers and ties), with Welch's t-test shown for comparison.

## Results (50 cities, 30 runs)

| Algorithm | Best | Mean | Std | Mean time (s) |
|---|---|---|---|---|
| SA | 568.99 | 596.96 | 19.04 | 0.150 |
| HC | 570.97 | 601.19 | 22.19 | 0.145 |
| GA | 581.41 | 611.71 | 21.39 | 0.695 |

- On 10 cities all three algorithms find the same route (290.31) in every run.
- SA is significantly better than the GA on 50 cities (Mann-Whitney p = 0.011, t-test p = 0.007); differences on 20–40 cities are not significant.
- The GA is about 4–5 times slower for the same number of evaluations.
- GA operators: 2-opt mutation performs much better than swap mutation; OX and PMX give similar results.

## Use of generative AI

Claude (Anthropic) was used as a learning tool and coding assistant: it explained the module topics, suggested code, and helped prepare `src/tsp.py`, the tests and this README from the notebook. I built and ran the notebook myself in Jupyter, reviewed and rewrote the explanations and comments in my own words, ran all the experiments and checked the results. AI use is declared in full in the report.
