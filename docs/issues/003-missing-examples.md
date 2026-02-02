# Issue 003: Missing warehouse and robotics integration examples

## Summary

The README shows basic usage examples but lacks domain-specific examples for the two most important use cases mentioned in needs analysis: warehouse simulation and robotics/AGV navigation.

## Problem Description

Current examples in README:
- ✅ Basic pathfinding
- ✅ Obstacles
- ✅ HPA* for large grids
- ✅ Dynamic replanning
- ✅ Path caching

Missing examples:
- ❌ Warehouse simulation (100 agents, congestion, equipment)
- ❌ Robotics/AGV navigation (multi-agent coordination)
- ❌ Game NPC navigation (fog of war, terrain costs)
- ❌ Integration patterns with real simulation loops

## Why This Matters

1. **Discoverability**: Users can't see if package fits their use case
2. **Learning curve**: Harder to figure out "how do I use this for X?"
3. **Trust**: No examples = unclear if package is production-ready
4. **Waresim integration**: Waresim team has to figure it out themselves

## Expected Behavior

**examples/** directory with domain-specific examples:

```
grid-pathfinding/
├── examples/
│   ├── README.md                   # Examples overview
│   ├── basic_usage.py              # Already in README
│   ├── obstacles.py                 # Wall navigation (from README)
│   ├── large_grid_hpastar.py        # HPA* example (from README)
│   ├── dynamic_replanning.py        # From README
│   ├── path_caching.py              # From README
│   ├── warehouse_simulation.py       # NEW: Waresim-like scenario
│   ├── warehouse_congestion.py      # NEW: 100 agents scenario
│   ├── robotics_agv.py              # NEW: Multi-agent coordination
│   ├── game_npc_navigation.py       # NEW: Game AI integration
│   └── operations_research.py       # NEW: Layout comparison
```

## Acceptance Criteria

### Example 1: Warehouse Simulation

**File**: `examples/warehouse_simulation.py`

Should demonstrate:
- 100 agents navigating warehouse
- Dynamic obstacles (other agents, equipment)
- Congestion avoidance
- Path caching for repeated routes
- Dynamic replanning when blocked

```python
"""
Complete warehouse simulation with 100 agents.
Demonstrates grid-pathfinding integration for realistic warehouse scenarios.
"""
from grid_pathfinding import Grid, find_path, PathCache
from grid_pathfinding.algorithms import DynamicReplanner, ReplanStrategy

class Warehouse:
    def __init__(self, width, length, height):
        self.grid = Grid(width, length, height)
        self.agents = []
        self.path_cache = PathCache(max_size=100)

    def add_shelf(self, x, y, z, length=1):
        """Add shelf (obstacle)"""
        for i in range(length):
            self.grid.set_obstacle(x + i, y, z, True)

class Agent:
    def __init__(self, id, warehouse):
        self.id = id
        self.warehouse = warehouse
        self.replanner = DynamicReplanner(strategy=ReplanStrategy.REPAIR)
        self.position = (0, 0, 0)
        self.current_path = []

    def plan_path_to(self, target):
        """Plan path using cache"""
        self.current_path = self.warehouse.path_cache.get_or_compute(
            self.warehouse.grid,
            self.position,
            target
        )

    def execute_move(self):
        """Execute next move, replanning if blocked"""
        if not self.current_path:
            return

        next_pos = self.current_path[0]

        # Check if blocked (by another agent or obstacle)
        if self.warehouse.grid.is_obstacle(*next_pos):
            # Replan from current position
            self.current_path = self.replanner.replan(
                self.warehouse.grid,
                self.current_path,
                self.position
            )

        # Move to next position
        self.position = self.current_path[0]
        self.current_path.pop(0)

# Simulation
warehouse = Warehouse(100, 100, 10)
warehouse.add_shelf(50, 50, 0, length=10)  # Shelf row

agents = [Agent(i, warehouse) for i in range(100)]

for step in range(1000):
    for agent in agents:
        agent.execute_move()

    print(f"Step {step}: Agents moved")
```

### Example 2: Robotics/AGV Coordination

**File**: `examples/robotics_agv.py`

Should demonstrate:
- Multiple AGVs coordinating routes
- Avoiding collisions
- Dynamic replanning
- Safety constraints

```python
"""
Automated Guided Vehicle (AGV) pathfinding example.
Demonstrates multi-agent coordination for warehouse automation.
"""
from grid_pathfinding import Grid, find_path
from grid_pathfinding.cost import CongestionCost

class AGV:
    def __init__(self, id, warehouse, capacity=1000):
        self.id = id
        self.warehouse = warehouse
        self.capacity = capacity
        self.current_load = 0
        self.position = (0, 0, 0)

    def plan_route_to(self, pickup_location):
        """Plan route avoiding other AGVs"""
        # Get all AGV positions
        agv_positions = [agv.position for agv in self.warehouse.agvs]

        # Apply congestion costs
        cost_fn = CongestionCost(
            agent_positions=agv_positions,
            radius=3,
            multiplier=0.7  # AGVs need more space
        )
        cost_fn.apply(self.warehouse.grid)

        # Find path
        path = find_path(self.warehouse.grid, self.position, pickup_location)
        return path
```

### Example 3: Game NPC Navigation

**File**: `examples/game_npc_navigation.py`

Should demonstrate:
- Fog of war (partial visibility)
- Terrain costs (mud vs road)
- Dynamic replanning (player moves)
- Integration with game loop

```python
"""
Game NPC navigation example.
Demonstrates pathfinding for game AI with fog of war and terrain.
"""
from grid_pathfinding import Grid, find_path
from grid_pathfinding.algorithms import DynamicReplanner

class GameWorld:
    def __init__(self, width, height):
        self.grid = Grid(width, height, 1)
        self.fog_of_war = set()  # Explored cells
        self.terrain_costs = {}  # Terrain modifiers

class NPC:
    def __init__(self, id, game_world):
        self.id = id
        self.world = game_world
        self.position = (0, 0)

    def plan_path_to_player(self, player_pos):
        """Navigate towards player using explored areas"""
        # Only see through fog of war
        visible_path = self._plan_with_fog_of_way(self.position, player_pos)
        return visible_path

    def _plan_with_fog_of_way(self, start, goal):
        """Plan path considering only explored areas"""
        # Implementation...
        pass
```

## Impact

- **High** for user adoption (examples are how users evaluate packages)
- **High** for Waresim integration (clear pattern to follow)
- **Medium** for documentation completeness

## Priority

**P2 - Medium Priority**
- Not a functional bug (package works)
- But significantly affects usability
- Low effort to add (examples only)

## Labels

`documentation`, `examples`, `usability`, `warehouse`, `robotics`, `games`

## Related Issues

- #001: CongestionCost class (needs example)
- #007: Integration documentation needed
