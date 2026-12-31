"""MGS I Base v2.0, suggested revision. Same rules as the suggested NetLogo version."""
import math
import random

# Social space (a torus).
ROWS, COLS = 21, 21

# Parameters.  <======== The place to enter parameter values.
INITIAL_PERCENT = 30
DENSITY = 0.3
PRESSURE = 7
SYNERGY = 8
EFFORT = 1
TICK_MAX = 100
SEED = None          # Set to an integer to make a run repeatable.

TOLERANCE = 1e-9     # Keeps floating-point rounding from deciding exact ties.
EMPTY = -1           # Spots hold EMPTY, 0 (non-contributor) or 1 (contributor).


def spots_by_distance():
    """Offsets to every other spot, grouped from the nearest distance to the farthest."""
    groups = {}
    for dx in range(-(COLS // 2), COLS - COLS // 2):
        for dy in range(-(ROWS // 2), ROWS - ROWS // 2):
            if (dx, dy) != (0, 0):
                groups.setdefault(dx * dx + dy * dy, []).append((dx, dy))
    return [groups[d] for d in sorted(groups)]


DISTANCE_GROUPS = spots_by_distance()
NEIGHBORS = {(x, y): [((x + dx) % COLS, (y + dy) % ROWS)
                      for group in DISTANCE_GROUPS[:2] for dx, dy in group]
             for x in range(COLS) for y in range(ROWS)}


def simulate(density=DENSITY, initial_percent=INITIAL_PERCENT, pressure=PRESSURE,
             synergy=SYNERGY, effort=EFFORT, tick_max=TICK_MAX, seed=SEED):
    """Return the percent of contributors at tick 0, 1, 2, ..."""
    rng = random.Random(seed)
    population = round(density * (COLS - 1) * (ROWS - 1))
    if population < 1:
        raise ValueError("density is too low: there are no agents")
    contributors = math.ceil(initial_percent * population / 100 - TOLERANCE)

    agents = rng.sample(list(NEIGHBORS), population)
    field = dict.fromkeys(NEIGHBORS, EMPTY)
    for i, spot in enumerate(agents):
        field[spot] = 1 if i < contributors else 0

    def withstands(spot):
        group = [field[s] for s in NEIGHBORS[spot] if field[s] != EMPTY]
        if not group:                       # A lone agent keeps its unused effort.
            ability = effort
        else:
            own = field[spot]
            ability = (effort * (1 - own)
                       + synergy * effort * (own + sum(group)) / (len(group) + 1))
        return ability > pressure + TOLERANCE

    def closest_empty(spot):
        x, y = spot
        for group in DISTANCE_GROUPS:
            empty = [s for s in (((x + dx) % COLS, (y + dy) % ROWS) for dx, dy in group)
                     if field[s] == EMPTY]
            if empty:
                return rng.choice(empty)
        return None

    history = [100 * contributors / population]
    for _ in range(tick_max):
        changed = False
        rng.shuffle(agents)
        for i, spot in enumerate(agents):
            if not withstands(spot):
                target = closest_empty(spot)
                if target is not None:
                    field[target], field[spot] = field[spot], EMPTY
                    agents[i] = target
                    changed = True
        rng.shuffle(agents)
        for spot in agents:
            if not withstands(spot):
                field[spot] = 1 - field[spot]
                changed = True
        count = sum(field[spot] for spot in agents)
        history.append(100 * count / population)
        if count in (0, population) or not changed:
            break
    return history


if __name__ == "__main__":
    import matplotlib.pyplot as plt

    history = simulate()
    plt.plot(range(len(history)), history)
    plt.ylim(bottom=0)
    plt.title('Contributors')
    plt.xlabel('ticks')
    plt.ylabel('% of population')
    plt.show()
