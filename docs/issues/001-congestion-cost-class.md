# Issue 001: Missing built-in CongestionCost class for warehouse scenarios

## Summary

The package supports custom costs via `set_cost()` but lacks a built-in `CongestionCost` class for warehouse multi-agent scenarios where 100 agents need to avoid congested areas naturally.

## Problem Description

Currently, users must manually implement congestion-aware pathfinding:

```python
# Current workaround (manual implementation required)
class CongestionCost:
    def __init__(self, agent_positions, radius=2, multiplier=0.5):
        self.agent_positions = agent_positions
        self.radius = radius
        self.multiplier = multiplier

    def apply_to_grid(self, grid):
        for x, y, z in grid.all_cells():
            nearby = sum(1 for pos in self.agent_positions
                        if distance(pos, (x,y,z)) <= self.radius)
            grid.set_cost(x, y, z, 1.0 + nearby * self.multiplier)

# Must be called before each pathfinding
cost_fn = CongestionCost(agents, radius=3)
cost_fn.apply_to_grid(grid)
path = find_path(grid, start, goal)
```

This is:
- Error-prone (users must implement correctly)
- Inefficient (iterates all cells)
- Not discoverable (no example in README)

## Expected Behavior

Built-in CongestionCost class that:

```python
from grid_pathfinding import Grid, find_path
from grid_pathfinding.cost import CongestionCost

grid = Grid(100, 100, 10)

# One-line setup
cost_fn = CongestionCost(
    agent_positions=[(10,10,0), (15,15,0)],
    radius=3,
    multiplier=0.5
)

# Apply costs efficiently
cost_fn.apply(grid)

# Path naturally avoids congested areas
path = find_path(grid, (0,0,0), (50,50,0))
```

## Why This Matters

1. **Warehouse scenarios**: 100 agents in warehouse = natural congestion
2. **Performance**: Manual implementation iterates ALL cells (inefficient for large grids)
3. **Discovery**: Users don't know this is possible
4. **Waresim integration**: Waresim team must implement workaround

## Impact

- **High priority** for Waresim use case (primary target scenario)
- **Medium priority** for robotics (multi-agent coordination)
- **Low priority** for games (usually use simpler cost models)

## Alternatives

**Current workaround**:
```python
# Users implement manually (see above)
```

**Better alternative**: Built-in class with efficient implementation:
```python
# Only mark affected cells (more efficient)
class CongestionCost:
    def apply(self, grid):
        for agent_pos in self.agent_positions:
            nearby_cells = grid.get_cells_in_radius(agent_pos, self.radius)
            for cell in nearby_cells:
                current = grid.get_cost(*cell)
                grid.set_cost(*cell, current * 1.5)
```

## Suggested Implementation

```python
# grid_pathfinding/cost.py

class CongestionCost:
    """
    Apply congestion-based movement costs to grid.

    Areas with more agents have higher movement costs,
    causing paths to naturally avoid congested areas.

    Args:
        agent_positions: List of (x, y, z) tuples representing agent locations
        radius: Distance from agent to consider "congested" (default: 3)
        multiplier: Cost multiplier per nearby agent (default: 0.5)

    Example:
        >>> from grid_pathfinding import Grid, find_path
        >>> from grid_pathfinding.cost import CongestionCost
        >>> grid = Grid(50, 50, 1)
        >>> costs = CongestionCost(
        ...     agent_positions=[(10,10,0), (15,15,0)],
        ...     radius=3,
        ...     multiplier=0.5
        ... )
        >>> costs.apply(grid)
        >>> path = find_path(grid, (0,0,0), (25,25,0))
        >>> # Path naturally avoids (10,10) and (15,15) areas
    """

    def __init__(self, agent_positions, radius=3, multiplier=0.5):
        self.agent_positions = agent_positions
        self.radius = radius
        self.multiplier = multiplier

    def apply(self, grid):
        """
        Apply congestion costs to grid.

        Note: This modifies the grid in-place. Costs are cumulative
        with existing cell costs.
        """
        for agent_pos in self.agent_positions:
            self._apply_agent_congestion(grid, agent_pos)

    def _apply_agent_congestion(self, grid, agent_pos):
        """Apply congestion cost for a single agent"""
        x, y, z = agent_pos

        # Get cells within radius
        for dx in range(-self.radius, self.radius + 1):
            for dy in range(-self.radius, self.radius + 1):
                for dz in range(-self.radius, self.radius + 1):
                    cell = (x + dx, y + dy, z + dz)

                    if not grid.is_valid(cell):
                        continue

                    current_cost = grid.get_cost(*cell)
                    new_cost = current_cost * (1.0 + self.multiplier)
                    grid.set_cost(*cell, new_cost)

    def update_positions(self, new_positions):
        """
        Update agent positions and reapply costs.

        More efficient than creating new CongestionCost object
        when agent positions change frequently.
        """
        self.agent_positions = new_positions
```

## Acceptance Criteria

- [ ] CongestionCost class exists in `grid_pathfinding.cost`
- [ ] Example in README showing congestion-aware pathfinding
- [ ] Efficient implementation (doesn't iterate all cells)
- [ ] Works with 3D grids
- [ ] Documented parameters (radius, multiplier)

## Priority

**P1 - High Priority** for warehouse/robotics use cases
**P3 - Low Priority** for simple game scenarios

## Labels

`enhancement`, `cost-function`, `warehouse`, `multi-agent`, `performance`

## Related Issues

- #002: Path validation method needed
- #007: Warehouse simulation example needed
