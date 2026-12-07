"""TSP: Hill Climber, Simulated Annealing and a Genetic Algorithm (functions from tsp.ipynb)."""
import math
import random

import pandas as pd

# set by prepare() so the functions below can use them, like in the notebook
coords = []
n = 0
dist = []


def load_cities(path='cities.csv'):
    """Read the cities file, with a clear message if it is missing."""
    try:
        return pd.read_csv(path)
    except FileNotFoundError:
        raise FileNotFoundError(path + ' not found - put it in the project folder')


def prepare(cities):
    """Store the coordinates, number of cities and distance table."""
    global coords, n, dist
    coords = list(zip(cities['X'], cities['Y']))
    n = len(cities)
    dist = [[distance(a, b) for b in range(n)] for a in range(n)]


# Function to calculate the distance between two cities
def distance(a, b):
    """Returns the straight-line distance between city a and city b."""
    xa, ya = coords[a]                 # coordinates of city a
    xb, yb = coords[b]                 # coordinates of city b
    return math.sqrt((xa - xb) ** 2 + (ya - yb) ** 2)   # Pythagoras


# Calculate the total distance of the route, including returning to the starting city
def route_length(route):
    """Return the total length of a route, including the return to the start."""
    total = 0

    # Go through each city in the route
    for i in range(len(route)):
        a = route[i]                          # current city
        b = route[(i + 1) % len(route)]       # next city; after the last one, go back to the first

        # Add the distance between the two cities
        total += dist[a][b]

    return total


# Reverse a section of the route between two randomly selected positions
def two_opt(route):
    """Reverse the part of the route between two random positions."""
    # Picking up two different positions in the route
    i, j = sorted(random.sample(range(len(route)), 2))

    # Reverses the cities between these two positions
    return route[:i] + route[i:j + 1][::-1] + route[j + 1:]


# Keep making small changes and only accept them if the route gets shorter
def hill_climber(route, iterations=20000, seed=1):
    """Keep a 2-opt change only if it makes the route shorter."""
    random.seed(seed)                     # get the same results each time
    current = route[:]                    # make a copy of the starting route
    current_length = route_length(current)
    history = [current_length]            # store the route length after each try

    for it in range(iterations):
        new = two_opt(current)            # make a small change to the route
        new_length = route_length(new)

        if new_length < current_length:   # keep the new route if it is shorter
            current = new
            current_length = new_length

        history.append(current_length)

    return current, current_length, history


# Simulated Annealing - sometimes accepts a longer route
def simulated_annealing(route, iterations=20000, start_temp=50, cooling=0.9995, seed=1):
    """Hill climber that sometimes accepts a longer route, less often as it cools."""
    random.seed(seed)                       # gets the same result each time
    current = route[:]                      # makes a copy of the starting route
    current_length = route_length(current)
    best = current[:]                       # saves the best route 
    best_length = current_length
    temp = start_temp                       # starts with a high temperature
    history = [best_length]

    for it in range(iterations):
        new = two_opt(current)              # trying to change the route
        new_length = route_length(new)
        change = new_length - current_length

        # accept a shorter route, or sometimes a longer one
        if change < 0 or random.random() < math.exp(-change / temp):
            current = new
            current_length = new_length

            # update the best route if a shorter one is found
            if current_length < best_length:
                best = current[:]
                best_length = current_length

        temp = temp * cooling               # lower the temperature each time
        history.append(best_length)

    return best, best_length, history


# Ordered crossover - takes part of one parent and fills the rest from the other
def ordered_crossover(p1, p2):
    """Ordered crossover: copy a slice of parent 1, fill the rest in parent 2's order."""
    size = len(p1)
    i, j = sorted(random.sample(range(size), 2))  # choose two positions
    child = [None] * size                        # create an empty child
    child[i:j + 1] = p1[i:j + 1]                 # copy part of parent 1

    fill = [c for c in p2 if c not in child]     # get the remaining cities from parent 2
    k = 0
    for pos in range(size):                      # fill the empty spaces
        if child[pos] is None:
            child[pos] = fill[k]
            k += 1
    return child


# Tournament selection - choose the shortest route from 3 random routes
def tournament(pop, lengths, k=3):
    """Return the shortest of k randomly chosen routes."""
    picks = random.sample(range(len(pop)), k)
    best = min(picks, key=lambda p: lengths[p])
    return pop[best]


# PMX crossover: combine two parent routes to create a new route
def pmx_crossover(p1, p2):
    """Partially mapped crossover: copy a slice of parent 1, map parent 2's cities."""
    size = len(p1)

    # Choose two random positions for the crossover
    i, j = sorted(random.sample(range(size), 2))
    child = [None] * size

    # Copy part of the first parent into the child
    child[i:j + 1] = p1[i:j + 1]

    # Add cities from the second parent using the mapping
    for pos in range(i, j + 1):
        city = p2[pos]

        if city in child:
            continue

        target = pos

        # Find an empty position for the city
        while i <= target <= j:
            target = p2.index(p1[target])

        child[target] = city

    # Fill any remaining empty positions from the second parent
    for pos in range(size):
        if child[pos] is None:
            child[pos] = p2[pos]

    return child


# Swap mutation: choose two cities and swap their positions
def swap_mutation(route):
    """Swap two random cities in the route."""
    new = route[:]
    i, j = random.sample(range(len(new)), 2)

    new[i], new[j] = new[j], new[i]

    return new


# Genetic Algorithm - improve a group of routes over several generations
def genetic_algorithm(route, generations=200, pop_size=100, mutation_rate=0.3, seed=1,
                      crossover=ordered_crossover, mutation=two_opt):
    """Evolve a population of routes with selection, crossover, mutation and elitism."""
    random.seed(seed)
    pop = []                                         # create the starting population
    for p in range(pop_size):
        r = route[:]
        random.shuffle(r)
        pop.append(r)

    lengths = [route_length(r) for r in pop]
    bi = lengths.index(min(lengths))                 # find the shortest route
    best = pop[bi][:]
    best_length = lengths[bi]
    history = [best_length]

    for g in range(generations):
        order = sorted(range(pop_size), key=lambda p: lengths[p])
        new_pop = [pop[order[0]][:], pop[order[1]][:]]  # keep the 2 best routes

        while len(new_pop) < pop_size:
            p1 = tournament(pop, lengths)              # select the first parent
            p2 = tournament(pop, lengths)              # select the second parent
            child = crossover(p1, p2)                          # create a new route

            if random.random() < mutation_rate:         # apply mutation sometimes
                child = mutation(child)

            new_pop.append(child)

        pop = new_pop
        lengths = [route_length(r) for r in pop]
        bi = lengths.index(min(lengths))

        if lengths[bi] < best_length:                  # save it if it is the best so far
            best = pop[bi][:]
            best_length = lengths[bi]

        history.append(best_length)

    return best, best_length, history


def main():
    """Run SA on all 50 cities, print the distance and save the route."""
    cities = load_cities('cities.csv')
    prepare(cities)
    random.seed(1)                       # same starting route as Step 4
    route = list(range(n))
    random.shuffle(route)
    best_route, best_length, history = simulated_annealing(route)   # same as Step 6
    print('Total distance of the best route:', round(best_length, 2))
    order = pd.DataFrame({'Order': range(1, n + 1),
                          'City': [cities['City'][c] for c in best_route]})
    order.to_csv('best_route.csv', index=False)
    print('Route order saved to best_route.csv')


if __name__ == '__main__':
    main()