"""Simple tests for the TSP functions. Run with: python -m pytest tests"""
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import tsp  # noqa: E402

# A 3 x 4 rectangle: the best tour goes round the edge (length 14)
tsp.prepare(pd.DataFrame({'City': ['A', 'B', 'C', 'D'],
                          'X': [0, 3, 3, 0], 'Y': [0, 0, 4, 4]}))


def test_distance_is_pythagoras():
    """Distance from (0,0) to (3,4) should be 5."""
    assert tsp.distance(0, 2) == 5


def test_route_length_returns_to_start():
    """Going round the rectangle and back to the start is 3 + 4 + 3 + 4 = 14."""
    assert tsp.route_length([0, 1, 2, 3]) == 14


def test_operators_keep_routes_valid():
    """2-opt, swap, OX and PMX must keep every city exactly once."""
    p1, p2 = list(range(10)), [3, 7, 1, 9, 0, 5, 2, 8, 6, 4]
    for _ in range(200):
        assert sorted(tsp.two_opt(p1)) == p1
        assert sorted(tsp.swap_mutation(p1)) == p1
        assert sorted(tsp.ordered_crossover(p1, p2)) == p1
        assert sorted(tsp.pmx_crossover(p1, p2)) == p1


def test_algorithms_find_the_best_tour():
    """On the rectangle all three algorithms should find the tour of length 14."""
    start = [0, 2, 1, 3]
    assert tsp.hill_climber(start, iterations=500)[1] == 14
    assert tsp.simulated_annealing(start, iterations=500)[1] == 14
    assert tsp.genetic_algorithm(start, generations=20, pop_size=10)[1] == 14
