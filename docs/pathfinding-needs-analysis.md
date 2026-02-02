# Grid Pathfinding Package: Needs Analysis

## Executive Summary

**Problem Statement**: Waresim needs efficient, intelligent pathfinding for 100 autonomous agents navigating a 3D warehouse environment. Current specification mentions "greedy local movement" which is insufficient for optimal operations.

**Solution**: A separate, reusable `grid-pathfinding` package that provides A* pathfinding with advanced features (dynamic replanning, congestion avoidance, hierarchical optimization).

**Strategic Value**: This package serves BOTH Waresim's immediate needs AND provides a reusable tool for the broader Python ecosystem (games, robotics, simulations).

---

## Part 1: Waresim's Pathfinding Needs

### 1.1 Current Situation (What We Have)

**Specified in docs** (11-pathfinding.md):
```python
# Current: Simple greedy movement
def move_towards(self, target):
    next_cell = get_best_adjacent_cell(self.position, target)
    self.move_to(next_cell)
```

**Problems**:
1. ❌ Gets stuck behind U-shaped obstacles
2. ❌ No global path optimization
3. ❌ Wastes time on inefficient routes
4. ❌ No congestion awareness
5. ❌ No dynamic replanning

**Real-world impact**:
- Agent travels 50m for a task that requires 20m optimal
- 150% wasted movement time
- Direct impact on primary metric: orders/day

### 1.2 Waresim-Specific Requirements

#### R1: Grid-Based Navigation

**Need**: Navigate 3D grid representing warehouse layout

**Why**:
- Warehouses are naturally grid-structured (aisles, shelves, levels)
- Grid simplifies collision detection
- Efficient for 100+ agents

**Requirements**:
```python
# 3D grid with obstacles
grid = Grid3D(
    width=50,    # meters
    length=100,  # meters
    height=10,   # meters (shelf levels)
    cell_size=1.0,
    obstacles=[(5, 5, 2), (10, 8, 3), ...]  # Blocked cells
)

# Agent needs path from current to target
path = pathfinder.find_path(
    start=(0, 0, 0),
    goal=(25, 50, 2),
    grid=grid
)
# → [(0,0,0), (1,0,0), (2,0,0), ..., (25,50,2)]
```

#### R2: Obstacle Avoidance

**Need**: Navigate around static obstacles (shelves, walls, columns)

**Why**:
- Warehouses have permanent structures
- Agents cannot move through shelves
- U-shaped obstacles require planning

**Requirements**:
```python
# Shelf creates U-shaped obstacle
obstacles = [
    # Shelf blocking direct path
    (10, y, 0) for y in range(10, 20),
    (11, y, 0) for y in range(10, 20),
    # Opening at one end
]

# Pathfinding must navigate around
agent.position = (9, 15, 0)
target = (12, 15, 0)

# ❌ Greedy: Gets stuck (can't go through shelf)
# ✅ A*: Plans around shelf end
path = [(9,15,0), (9,16,0), (9,17,0), (9,18,0),
        (8,18,0), (7,18,0), (7,17,0), (7,16,0),
        (7,15,0), (8,15,0), (9,15,0), (10,15,0),
        (11,15,0), (12,15,0)]  # Goes around obstacle
```

#### R3: Dynamic Obstacles (Temporary Blockages)

**Need**: Replan when path is blocked by temporary obstacles

**Why**:
- Other agents blocking the way
- Temporary obstacles (spills, maintenance)
- Equipment placement changes
- Real warehouses are dynamic

**Requirements**:
```python
agent.plan_path_to(target)
# → Path: [(0,0), (1,0), (2,0), (3,0), ...]

# Agent reaches (2,0) but (3,0) is now blocked
if agent.detects_blockage():
    # Local repair around blockage
    new_path = agent.replan_around(blocked_position=(3,0))
    # → [(2,0), (2,1), (3,1), (3,0), ...]  # Go around
```

**Use cases**:
1. **Agent congestion**: High-traffic areas temporarily blocked
2. **Equipment placement**: Forklift left in aisle
3. **Spills/maintenance**: Aisle temporarily closed
4. **Dynamic events**: New obstacle appears during execution

#### R4: Congestion Awareness

**Need**: Avoid congested areas to minimize delays

**Why**:
- 100 agents in warehouse = contention
- Some zones naturally congested (packing stations)
- Time-based congestion patterns (morning picking rush)

**Requirements**:
```python
# Congestion cost function
def movement_cost(from_cell, to_cell, context):
    base_cost = 1.0

    # Check nearby agents
    nearby_agents = context.count_agents_near(to_cell, radius=3)

    # More agents = higher cost
    congestion_multiplier = 1.0 + (nearby_agents * 0.5)

    return base_cost * congestion_multiplier

# Result: Paths naturally avoid congested zones
# Agent A takes longer route through empty zone
# Rather than short route through congested packing area
```

**Impact**:
- Reduces wait times at bottlenecks
- Spreads agents across warehouse naturally
- Improves orders/day metric

#### R5: Time Efficiency

**Need**: Pathfinding must be fast enough for real-time decisions

**Why**:
- 100 agents × 1 decision/minute = 6000 pathfinding calls/hour
- Each call must complete in <50ms
- Agents need to replan frequently

**Requirements**:
```python
# Performance targets
grid = Grid(100×100×10)  # Large warehouse

# A* must be fast
path = pathfinder.find_path(start, goal, grid)
# Target: <50ms for typical path

# For very large warehouses
pathfinder = HierarchicalPathfinder(cluster_size=10)
# Target: <5ms using HPA* (100× faster)
```

#### R6: Memory Efficiency

**Need**: Pathfinding must not consume excessive memory

**Why**:
- 100 agents × cached paths = significant memory
- Q-tables also consume memory
- Total memory target: <500MB for 100 agents

**Requirements**:
```python
# Path caching with limits
path_cache = LRUCache(max_size=1000)

# Typical cached path
path = [(0,0), (1,0), ..., (25,50)]  # ~50 cells
# Memory per path: 50 × 24 bytes = ~1.2 KB
# 1000 paths = ~1.2 MB (acceptable)
```

#### R7: Spatial Queries

**Need**: Support 3D movement (elevators, ramps, multiple levels)

**Why**:
- Multi-level warehouses (mezzanines)
- Ramps between levels
- Elevators/lifts
- Drones that fly (future)

**Requirements**:
```python
# 3D pathfinding with elevation changes
path = pathfinder.find_path(
    start=(0, 0, 0),   # Ground floor
    goal=(25, 50, 2),  # Level 2
    grid=grid3d,
    allow_elevation_change=True
)

# Path includes ramps/elevators
# → [(0,0,0), (5,0,0), (5,0,1), ...]  # z coordinate changes
```

#### R8: Multiple Agent Types

**Need**: Different movement capabilities for different agents

**Why**:
- Pickers: Walk anywhere, 1.5 m/s
- Forklifts: Need wide aisles, 0.6 m/s
- Drones: Can fly over obstacles (future)
- Each type has different movement constraints

**Requirements**:
```python
# Agent-specific pathfinding
class PickerAgent:
    capabilities = {
        'can_climb_stairs': True,
        'can_fly': False,
        'min_turning_radius': 0,
        'max_slope': 0.0  # Flat only
    }

class ForkliftAgent:
    capabilities = {
        'can_climb_stairs': False,
        'can_fly': False,
        'min_turning_radius': 2.0,  # Needs space to turn
        'max_slope': 0.05,  # Small ramps OK
        'requires_width': 2.0  # Needs 2-cell wide path
    }

# Pathfinding respects capabilities
path = pathfinder.find_path(
    start, goal, grid,
    agent_capabilities=agent.capabilities
)
```

---

### 1.3 Quantified Requirements

| Requirement | Metric | Target |
|-------------|--------|--------|
| **Path optimality** | Deviation from optimal | <10% from optimal Manhattan |
| **Computation time** | Small warehouse (50×100×10) | <50ms per path |
| **Computation time** | Large warehouse (200×200×10) | <5ms per path (with HPA*) |
| **Memory usage** | Per cached path | ~1.5 KB |
| **Memory usage** | Total pathfinding | <10 MB (including cache) |
| **Success rate** | Path found when exists | >99% |
| **Replanning time** | Local repair | <20ms |
| **Cache hit rate** | Repeated routes | >60% |

---

## Part 2: Beyond Waresim - Broader Needs

### 2.1 Target Users Outside Waresim

#### User Group 1: Game Developers

**Who**: Indie game developers, game studios

**Use cases**:
- **RPG games**: Characters navigate dungeons, towns
- **Strategy games**: Units move across terrain
- **Puzzle games**: Block-pushing, pathfinding challenges
- **Simulation games**: City builders, park sims

**Why they need grid-pathfinding**:
```python
# RPG Example: Party member navigating dungeon
from pathfinding import AStar

dungeon_grid = Grid(
    width=50, height=50,
    obstacles=walls, doors, traps
)

# Party member moves to treasure
hero_path = pathfinder.find_path(
    start=hero.position,
    goal=treasure.position,
    grid=dungeon_grid,
    cost_function=danger_cost  # Avoid dangerous tiles
)

# Visualize path
render_path(hero_path, color='yellow')
```

**Specific game needs**:
- Fog of war (partial visibility)
- Terrain costs (grass vs road vs mud)
- Dangerous areas (monsters, traps)
- Real-time replanning (dynamic world)

**Market size**: Large (indie devs + studios)

#### User Group 2: Robotics/Simulation

**Who**: Robotics researchers, simulation developers

**Use cases**:
- **Warehouse robots**: Similar to Waresim!
- **AGV (Automated Guided Vehicles)**: Factory navigation
- **Drone navigation**: Indoor flight paths
- **Swarm robotics**: Multi-agent coordination

**Why they need grid-pathfinding**:
```python
# Robotics Example: Warehouse robot fleet
from pathfinding import AStar, CongestionCost

warehouse_grid = Grid(
    layout=floor_plan,
    obstacles=shelves,
    dynamic_zones=[charging_stations, loading_docks]
)

# Robot plans route with traffic awareness
robot_path = pathfinder.find_path(
    start=robot.current_location,
    goal=pickup_location,
    grid=warehouse_grid,
    cost_function=CongestionCost(
        agent_positions=other_robots,
        radius=2.0
    )
)

# Robot executes path with sensor feedback
while robot.executing_path:
    if robot.detects_obstacle():
        robot.replan()  # Dynamic replanning
```

**Specific robotics needs**:
- Real-time sensor integration
- Dynamic obstacle avoidance
- Multi-agent coordination
- Safety constraints

**Market size**: Growing rapidly (automation, logistics)

#### User Group 3: Data Science / Operations Research

**Who**: OR analysts, supply chain optimizers

**Use cases**:
- **Facility layout optimization**: Test different warehouse layouts
- **Route optimization**: Minimize travel distance
- **Bottleneck analysis**: Identify congestion points
- **Simulation studies**: What-if scenarios

**Why they need grid-pathfinding**:
```python
# OR Example: Compare warehouse layouts
from pathfinding import AStar
from statistics import mean

layouts = ['layout_A.csv', 'layout_B.csv', 'layout_C.csv']

for layout in layouts:
    grid = Grid.from_csv(layout)

    # Simulate 1000 random routes
    distances = []
    for _ in range(1000):
        start, goal = random_positions()
        path = pathfinder.find_path(start, goal, grid)
        distances.append(path_length(path))

    # Compare average travel distance
    print(f"{layout}: {mean(distances):.1f} avg distance")

# Layout A: 45.2m avg
# Layout B: 38.7m avg ← Best
# Layout C: 52.1m avg
```

**Specific OR needs**:
- Batch pathfinding (1000s of routes)
- Statistical analysis
- Layout comparison tools
- Optimization integration

**Market size**: Niche but high-value

---

### 2.2 Feature Requirements by User Type

| Feature | Waresim | Games | Robotics | OR | Priority |
|---------|---------|-------|----------|-----|----------|
| **Basic A*** | ✅ Critical | ✅ Critical | ✅ Critical | ✅ Critical | P0 |
| **3D support** | ✅ Critical | ⚠️ Nice | ✅ Critical | ⚠️ Nice | P0 |
| **Dynamic replanning** | ✅ Critical | ✅ Nice | ✅ Critical | ❌ No | P0 |
| **Congestion avoidance** | ✅ Critical | ⚠️ Nice | ✅ Critical | ❌ No | P1 |
| **Terrain costs** | ⚠️ Nice | ✅ Critical | ✅ Critical | ⚠️ Nice | P1 |
| **Hierarchical (HPA*)** | ⚠️ Nice | ✅ Nice | ✅ Critical | ✅ Critical | P1 |
| **Path caching** | ✅ Important | ⚠️ Nice | ✅ Important | ❌ No | P1 |
| **Visualization** | ⚠️ Nice | ✅ Critical | ⚠️ Nice | ⚠️ Nice | P2 |
| **Fog of war** | ❌ No | ✅ Nice | ⚠️ Nice | ❌ No | P2 |

**Conclusion**: Core A* features (P0) satisfy ALL users. Advanced features address specific needs.

---

## Part 3: Functional Requirements Specification

### 3.1 Core Functionality (P0 - MVP)

#### FR-1: Basic A* Pathfinding

**Description**: Find optimal path on 3D grid with obstacles

**Interface**:
```python
def find_path(start: Tuple[int,int,int],
              goal: Tuple[int,int,int],
              grid: Grid) -> List[Tuple[int,int,int]]:
    """
    Find path from start to goal using A* algorithm.

    Args:
        start: Starting position (x, y, z)
        goal: Target position (x, y, z)
        grid: Grid with obstacles

    Returns:
        List of positions from start to goal inclusive
        None if no path exists

    Example:
        >>> path = find_path((0,0,0), (5,5,0), grid)
        >>> path
        [(0,0,0), (1,0,0), (2,0,0), (3,1,0), (4,2,0), (5,5,0)]
    """
```

**Acceptance criteria**:
- ✅ Returns optimal path for unweighted grid
- ✅ Returns None if goal unreachable
- ✅ Handles obstacles correctly
- ✅ Completes in <50ms for 100×100×10 grid
- ✅ Handles 3D coordinates (z axis)

**Tests**:
```python
def test_astar_simple_path():
    grid = Grid(10, 10, 1, obstacles=[])
    path = find_path((0,0,0), (5,5,0), grid)
    assert path is not None
    assert path[0] == (0,0,0)
    assert path[-1] == (5,5,0)

def test_astar_with_obstacle():
    grid = Grid(10, 10, 1, obstacles=[(3, y, 0) for y in range(10)])
    path = find_path((0,5,0), (5,5,0), grid)
    assert (3,5,0) not in path  # Goes around obstacle

def test_astar_no_path():
    grid = Grid(10, 10, 1, obstacles=[
        (x, y, 0) for x in range(10) for y in range(10)
    ])
    path = find_path((0,0,0), (5,5,0), grid)
    assert path is None  # Completely blocked
```

#### FR-2: Heuristic Functions

**Description**: Support multiple heuristics for different movement types

**Interface**:
```python
class Heuristic(ABC):
    @abstractmethod
    def estimate(self, from_pos, to_pos) -> float:
        """Estimate cost from position to goal"""
        pass

class ManhattanHeuristic(Heuristic):
    """For 4-directional movement (no diagonals)"""
    def estimate(self, from_pos, to_pos):
        return abs(from_pos[0] - to_pos[0]) + \
               abs(from_pos[1] - to_pos[1]) + \
               abs(from_pos[2] - to_pos[2])

class EuclideanHeuristic(Heuristic):
    """For 8-directional movement (with diagonals)"""
    def estimate(self, from_pos, to_pos):
        return sqrt(sum((a-b)**2 for a, b in zip(from_pos, to_pos)))
```

**Acceptance criteria**:
- ✅ Heuristic must be admissible (never overestimates)
- ✅ Manhattan is optimal for 4-directional
- ✅ Euclidean is optimal for 8-directional
- ✅ Heuristic computation is fast (<1ms)

#### FR-3: Custom Cost Functions

**Description**: Allow users to specify custom movement costs

**Interface**:
```python
class CostFunction(ABC):
    @abstractmethod
    def calculate(self, from_pos, to_pos, context) -> float:
        """Calculate cost of moving from one cell to another"""
        pass

class CongestionCost(CostFunction):
    def __init__(self, agent_positions, radius=2):
        self.agent_positions = agent_positions
        self.radius = radius

    def calculate(self, from_pos, to_pos, context):
        base_cost = 1.0

        # Count nearby agents
        nearby = sum(
            1 for pos in self.agent_positions
            if distance(to_pos, pos) <= self.radius
        )

        # More agents = higher cost
        return base_cost * (1.0 + nearby * 0.5)
```

**Usage**:
```python
cost_fn = CongestionCost(
    agent_positions=[agent.position for agent in agents],
    radius=3
)
path = pathfinder.find_path(start, goal, grid, cost_fn=cost_fn)
```

---

### 3.2 Advanced Functionality (P1 - Important)

#### FR-4: Dynamic Replanning

**Description**: Replan path when encountering dynamic obstacles

**Interface**:
```python
def replan_path(original_path: List[Tuple],
                current_position: Tuple,
                blocked_position: Tuple,
                grid: Grid) -> List[Tuple]:
    """
    Replan path around blocked position.

    Args:
        original_path: Previously planned path
        current_position: Where agent is now
        blocked_position: Newly blocked cell
        grid: Updated grid with obstacle

    Returns:
        New path from current_position to goal

    Strategies:
        1. Local repair (fast, near optimal)
        2. Full replan (slow, optimal)
    """
```

**Acceptance criteria**:
- ✅ Returns path avoiding blocked position
- ✅ Completes in <20ms for local repair
- ✅ Falls back to full replan if local repair fails
- ✅ Preserves as much of original path as possible

#### FR-5: Hierarchical Pathfinding (HPA*)

**Description**: Fast pathfinding for very large grids

**Interface**:
```python
class HierarchicalPathfinder:
    def __init__(self, grid, cluster_size=10):
        """
        Create hierarchical pathfinder.

        Args:
            grid: Large grid (e.g., 500×500)
            cluster_size: Size of clusters (e.g., 10×10)
        """
        self.grid = grid
        self.clusters = self._build_clusters(cluster_size)
        self.cluster_graph = self._build_cluster_graph()

    def find_path(self, start, goal):
        """
        Find path using hierarchical search.

        Returns:
            Path from start to goal
            Faster than A* for large grids.
        """
        # High-level: Find cluster path
        cluster_path = self._find_cluster_path(start, goal)

        # Low-level: A* within each cluster
        full_path = []
        for i in range(len(cluster_path) - 1):
            segment = a_star(
                cluster_path[i].entry,
                cluster_path[i+1].exit,
                cluster_path[i]
            )
            full_path.extend(segment)

        return full_path
```

**Acceptance criteria**:
- ✅ 10-100× faster than A* for large grids (>1000 cells)
- ✅ Path is within 10% of optimal
- ✅ Completes in <5ms for 200×200×10 grid

#### FR-6: Path Caching

**Description**: Cache commonly-used paths to avoid recomputation

**Interface**:
```python
class PathCache:
    def __init__(self, max_size=1000):
        """
        LRU cache for paths.

        Args:
            max_size: Maximum number of cached paths
        """
        self.cache = OrderedDict()
        self.max_size = max_size

    def get(self, start, goal, grid_version):
        """
        Get cached path if available and valid.

        Returns:
            Cached path or None
        """
        key = (start, goal, grid_version)

        if key in self.cache:
            path = self.cache[key]
            if self._is_valid(path):
                self.cache.move_to_end(key)  # LRU
                return path
            else:
                del self.cache[key]  # Invalid

        return None

    def set(self, start, goal, grid_version, path):
        """Cache a path"""
        key = (start, goal, grid_version)
        self.cache[key] = path

        while len(self.cache) > self.max_size:
            self.cache.popitem(last=False)  # Remove oldest
```

**Acceptance criteria**:
- ✅ Cache hit rate >60% for repeated routes
- ✅ Validates cached paths (checks for new obstacles)
- ✅ Memory usage <10 MB for 1000 cached paths
- ✅ Thread-safe for concurrent access

---

### 3.3 Nice-to-Have Functionality (P2)

#### FR-7: Path Visualization

**Description**: Visualize paths for debugging and analysis

**Interface**:
```python
def visualize_path(grid, path, output_file=None):
    """
    Create 2D visualization of path.

    Args:
        grid: Grid with obstacles
        path: Path to visualize
        output_file: Save PNG if provided, otherwise show

    Example:
        >>> visualize_path(grid, path, 'path.png')
        Creates path.png with path drawn on grid
    """
```

#### FR-8: Fog of War

**Description**: Pathfinding with partial visibility

**Use case**: Games where player only sees explored areas

```python
def find_path_with_fog(start, goal, grid, visible_cells):
    """
    Find path through partially-known grid.

    Args:
        visible_cells: Set of cells player has seen
        unknown_cost: Cost to enter unknown cell (default: high)

    Strategy:
        1. Plan through known cells
        2. Add buffer at boundary of visibility
        3. Replan as new areas discovered
    """
```

---

## Part 4: Non-Functional Requirements

### 4.1 Performance

| Metric | Target | Measurement |
|--------|--------|-------------|
| **Small grids** (<1000 cells) | <50ms | Average find_path() time |
| **Large grids** (>10000 cells) | <5ms | With HPA* |
| **Memory per path** | <2 KB | Including metadata |
| **Total memory** | <10 MB | Including cache |
| **Cache hit rate** | >60% | For repeated routes |
| **Replanning** | <20ms | Local repair |

### 4.2 Reliability

| Metric | Target |
|--------|--------|
| **Success rate** | >99% (path found when exists) |
| **Crash rate** | 0% (no crashes on invalid input) |
| **Determinism** | Same input = same output |
| **Thread safety** | Safe for concurrent reads |

### 4.3 Usability

| Metric | Target |
|--------|--------|
| **API simplicity** | <3 lines for basic usage |
| **Documentation** | 100% public API documented |
| **Examples** | ≥5 working examples |
| **Learning curve** | <30 minutes to basics |

### 4.4 Compatibility

| Metric | Target |
|--------|--------|
| **Python version** | 3.9+ |
| **Dependencies** | <5 external packages |
| **Platform** | Windows, Linux, macOS |
| **Integration** | Easy with numpy, pygame, matplotlib |

---

## Part 5: Success Criteria

### 5.1 For Waresim

The package is successful for Waresim if:

- ✅ Reduces average agent distance by ≥30%
- ✅ Increases orders/day by ≥20%
- ✅ Pathfinding overhead <5% of simulation time
- ✅ No pathfinding-related crashes in 1000h simulation
- ✅ Agents successfully navigate around obstacles
- ✅ Congestion naturally avoided

### 5.2 For External Users

The package is successful for external users if:

- ✅ PyPI downloads >1000/month
- ✅ GitHub stars >100
- ✅ Issues resolved within 1 week
- ✅ Examples run without modification
- ✅ Documentation is clear and complete

### 5.3 For Development Team

The package is successful if:

- ✅ Development took <15 days
- ✅ Test coverage >90%
- ✅ API remains stable across 3 releases
- ✅ No critical bugs in first 6 months
- ✅ Easy to maintain (<1 day/month)

---

## Part 6: User Stories

### Story 1: Waresim Developer

> **As** a Waresim developer
> **I want** agents to find optimal paths in the warehouse
> **So that** they minimize travel time and increase orders/day

**Acceptance**:
```python
# Simple integration
from pathfinding import AStar

agent = Agent("A001")
pathfinder = AStar()

# Plan optimal path
path = pathfinder.find_path(
    start=agent.position,
    goal=task.target_location,
    grid=warehouse.grid
)

# Agent follows path
agent.follow_path(path)
```

### Story 2: Game Developer

> **As** an indie game dev
> **I want** NPCs to navigate around obstacles in my dungeon
> **So that** they can chase the player realistically

**Acceptance**:
```python
from pathfinding import AStar

dungeon = load_dungeon('level1.txt')
pathfinder = AStar(heuristic=Manhattan())

# Monster chases player
while monster_alive:
    path = pathfinder.find_path(
        start=monster.position,
        goal=player.position,
        grid=dungeon.grid
    )
    monster.move_along(path)
```

### Story 3: Robotics Engineer

> **As** a warehouse automation engineer
> **I want** robots to plan collision-free routes
> **So that** they operate safely and efficiently

**Acceptance**:
```python
from pathfinding import HierarchicalPathfinder, CongestionCost

pathfinder = HierarchicalPathfinder(
    cluster_size=10,
    cost_function=CongestionCost(other_robot_positions)
)

# Robot plans efficient, traffic-aware route
route = pathfinder.find_path(
    start=robot.location,
    goal=pickup_point,
    grid=warehouse.grid
)

# Replan if obstacles detected
if robot.detects_dynamic_obstacle():
    route = pathfinder.replan(route, robot.location)
```

---

## Part 7: Constraints & Assumptions

### 7.1 Constraints

**Technical**:
- Must use Python 3.9+
- Must not depend on heavy packages (numpy, scipy OK, torch NO)
- Must be pure Python (no C extensions required)
- Must work on Windows, Linux, macOS

**Resource**:
- Development time: <15 days
- Team size: 1-2 developers
- Budget: Minimal (free/open-source)

**Integration**:
- Must integrate cleanly with Waresim
- Must not break existing Waresim API
- Must be optional (Waresim works without it)

### 7.2 Assumptions

**Environment**:
- Grid is static (or slowly changing)
- Grid cells are uniform size
- Movement is cell-to-cell (not continuous)

**Users**:
- Have basic Python knowledge
- Understand coordinate systems
- Familiar with pathfinding concepts (or can learn)

**Usage**:
- Single-threaded pathfinding (no parallel searches needed)
- Paths computed on-demand (not pre-computed)
- Cache size limited by memory

---

## Part 8: Risk Analysis

### 8.1 Technical Risks

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| **Performance issues** | Medium | High | Profile early, HPA* fallback |
| **Memory leaks** | Low | Medium | Careful cache management, tests |
| **Threading bugs** | Low | High | Avoid threading, use GIL |
| **API instability** | Medium | Medium | Version carefully, document changes |

### 8.2 Project Risks

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| **Scope creep** | High | High | Strict MVP, defer P2 features |
| **Team availability** | Medium | High | Package is optional, can delay |
| **Low adoption** | Medium | Medium | Good docs, examples, marketing |

---

## Part 9: Requirements Traceability

### 9.1 Requirements → Features

| Requirement | Feature | Priority |
|-------------|---------|----------|
| R1: Grid navigation | FR-1: Basic A* | P0 |
| R2: Obstacle avoidance | FR-1: Basic A* | P0 |
| R3: Dynamic obstacles | FR-4: Dynamic replanning | P0 |
| R4: Congestion avoidance | FR-3: Custom costs | P1 |
| R5: Time efficiency | FR-5: HPA* | P1 |
| R6: Memory efficiency | FR-6: Path caching | P1 |
| R7: 3D movement | FR-1: 3D support | P0 |
| R8: Multiple agent types | FR-3: Custom costs | P2 |

### 9.2 User Stories → Requirements

| User Story | Requirements |
|------------|--------------|
| Waresim developer | R1, R2, R3, R4, R5, R6, R7, R8 |
| Game developer | R1, R2, R7, FR-8: Fog of war |
| Robotics engineer | R1, R2, R3, R4, R5, R7, R8 |
| OR analyst | R1, R5, FR-7: Visualization |

---

## Part 10: Open Questions

### Questions for Stakeholders

1. **Performance target**: Is <50ms acceptable for A* on 100×100×10 grid?
2. **Memory limit**: Is <10MB acceptable for pathfinding memory?
3. **3D requirement**: Is z-axis (elevation) support critical or nice-to-have?
4. **Dynamic obstacles**: How frequently do obstacles change (affects caching strategy)?
5. **Multi-agent**: Do we need coordinated pathfinding (multiple agents planning together)?

### Questions to Answer During Design

1. **Grid representation**: Dict or 2D/3D array? (Impacts performance)
2. **Path format**: List of tuples or custom Path object? (Impacts API)
3. **Error handling**: Raise exceptions or return None for invalid path? (Impacts usage)
4. **Heuristic selection**: Auto-detect based on movement type or explicit parameter? (Impacts usability)

---

## Conclusion

The `grid-pathfinding` package has **well-defined, high-value needs**:

### For Waresim (Primary User)
- ✅ Optimal agent navigation
- ✅ Obstacle avoidance (static + dynamic)
- ✅ Congestion awareness
- ✅ Performance for 100 agents

### For External Users (Secondary Market)
- ✅ Game developers (NPC navigation)
- ✅ Robotics (AGV route planning)
- ✅ Operations Research (Layout optimization)

### Key Success Factors
1. **Performance** must be excellent (<50ms typical, <5ms with HPA*)
2. **API** must be simple (<3 lines basic usage)
3. **Documentation** must be comprehensive
4. **Integration** must be painless (pip install, 5 minutes to first path)

**Recommendation**: Proceed with package extraction if team resources allow. The needs are clear, requirements are achievable, and strategic value is high.

**Alternative**: Integrate into Waresim if resources constrained (functionally equivalent, less reuse).
