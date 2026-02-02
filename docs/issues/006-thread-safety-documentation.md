# Issue 006: Thread safety and concurrent access not documented

## Summary

The README does not specify whether the package is thread-safe. This is critical for:
- Multi-threaded simulations (Waresim with 100+ agents)
- Multi-processing pathfinding
- Concurrent cache access
- Shared Grid state modification

## Problem Description

Unclear thread safety model:

```python
from grid_pathfinding import Grid, PathCache
from threading import Thread

grid = Grid(100, 100, 10)
cache = PathCache(max_size=100)

# Problem: Can multiple threads access grid simultaneously?
def worker_thread(start, goal):
    path = find_path(grid, start, goal)
    cache.get_or_compute(grid, start, goal)

threads = [
    Thread(target=worker_thread, args=(0, 50)),
    Thread(target=worker_thread, args=(50, 100)),
    Thread(target=worker_thread, args=(25, 75))
]
threads[0].start()
threads[1].start()
threads[2].start()

# Questions:
# 1. Is find_path() thread-safe?
# 2. Is PathCache.get_or_compute() thread-safe?
# 3. Is Grid.set_obstacle() thread-safe?
# 4. Do we need locks?
```

## Expected Behavior

Documentation should clearly state:

1. **What is thread-safe?**
   - ✅ Thread-safe: Can be called concurrently from multiple threads
   - ⚠️ Not thread-safe: Must use external locking
   - ❌ Unknown: Not tested, use at your own risk

2. **How to use safely in multi-threaded context?**
   ```python
   # Option 1: Document that thread-safety is user's responsibility
   # Option 2: Provide thread-safe wrapper classes
   # Option 3: Use threading.Lock internally
   ```

## Why This Matters

### For Waresim

Waresim will use pathfinding with 100 agents potentially running in parallel:

```python
# Waresim scenario
class Simulation:
    def __init__(self):
        self.agents = [Agent(i) for i in range(100)]
        self.pathfinder = AStar()
        self.grid = Grid(100, 100, 10)

    def update_parallel(self):
        """Update all agents in parallel"""
        from concurrent.futures import ThreadPoolExecutor

        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = []
            for agent in self.agents:
                future = executor.submit(
                    agent.plan_path,
                    self.grid,
                    agent.target
                )
                futures.append(future)
```

**Risks**:
- **Race conditions**: Grid state modified while reading
- **Cache corruption**: Concurrent writes to cache
- **Lost updates**: set_obstacle() calls lost

### For External Users

**Game servers**: Multiple NPCs planning paths concurrently
**Robotics**: Multiple AGVs computing routes simultaneously
**Operations research**: Batch pathfinding for optimization

## Questions Needing Answers

1. **Grid**
   - Is `Grid.is_obstacle()` thread-safe?
   - Is `Grid.set_obstacle()` thread-safe?
   - Can multiple threads read Grid simultaneously?

2. **Pathfinding**
   - Is `find_path()` thread-safe?
   - Does it modify Grid state?
   - Can multiple A* searches run concurrently on same Grid?

3. **Cache**
   - Is `PathCache.get_or_compute()` thread-safe?
   - Is `PathCache` safe for concurrent writes?
   - Does it use internal locking?

4. **Heuristics**
   - Are heuristic functions thread-safe?
   - Do they have internal state?

## Acceptance Criteria

- [ ] Thread safety is documented in README
- [ ] Thread safety is documented in API reference
- [ ] Examples show multi-threaded usage (if supported)
- [ ] Warnings about unsafe operations (if not supported)
- [ ] Consider providing thread-safe wrapper classes (if needed)

## Suggested Documentation

### Option A: Document as Not Thread-Safe (Simple)

**README.md**:
```markdown
## Thread Safety

This package is **not thread-safe**.

The Grid, Pathfinder, and Cache objects are designed for single-threaded use. For multi-threaded scenarios:

**Safe pattern** (one thread per object):
```python
from concurrent.futures import ThreadPoolExecutor

# Safe: Each thread gets own objects
def worker(start, goal):
    grid = Grid(100, 100, 10)  # Thread-local grid
    return find_path(grid, start, goal)

with ThreadPoolExecutor() as executor:
    futures = [executor.submit(worker, s, g) for s, g in pairs]
    results = [f.result() for f in futures]
```

**Unsafe pattern** (shared state):
```python
# UNSAFE: Multiple threads sharing grid
grid = Grid(100, 100, 10)

with ThreadPoolExecutor() as executor:
    # ❌ Race conditions!
    futures = [executor.submit(find_path, grid, s, g) for s, g in pairs]
```

**For shared state, use external locking**:
```python
import threading

lock = threading.Lock()

def find_path_safe(grid, start, goal):
    with lock:
        return find_path(grid, start, goal)
```
```

### Option B: Make Thread-Safe (Better)

**Implementation**:
```python
# grid_pathfinding/threadsafe.py

from threading import RLock

class ThreadSafeGrid:
    """Thread-safe wrapper for Grid"""
    def __init__(self, grid):
        self._grid = grid
        self._lock = RLock()

    def is_obstacle(self, x, y, z):
        with self._lock:
            return self._grid.is_obstacle(x, y, z)

    def set_obstacle(self, x, y, z, is_obstacle=True):
        with self._lock:
            self._grid.set_obstacle(x, y, z, is_obstacle)

    # ... other methods ...

class ThreadSafePathCache:
    """Thread-safe wrapper for PathCache"""
    def __init__(self, cache):
        self._cache = cache
        self._lock = RLock()

    def get_or_compute(self, grid, start, goal, algorithm=None):
        with self._lock:
            return self._cache.get_or_compute(grid, start, goal, algorithm)
```

## Impact

- **High priority** for Waresim (100 agents)
- **Medium priority** for games/robotics
- **Safety issue**: Could cause subtle bugs in multi-threaded code

## Recommendations

### Immediate (P1 - Document Current State)

Add to README:

```markdown
## Thread Safety

**Current Version**: Not thread-safe

This package is designed for single-threaded use. For multi-threaded scenarios:

1. **Use separate objects per thread** (recommended)
2. **External locking** for shared objects
3. **Avoid concurrent Grid modifications**

See examples/threading.py for patterns.
```

### Future (P2 - Add Thread-Safe Classes)

Create `grid_pathfinding.threadsafe` module with:
- `ThreadSafeGrid`
- `ThreadSafePathCache`
- `ThreadSafePathfinder`

## Workarounds

### Option 1: External Locking

```python
import threading

class ThreadSafePathfinder:
    def __init__(self, pathfinder):
        self.pathfinder = pathfinder
        self.lock = threading.Lock()

    def find_path(self, grid, start, goal):
        with self.lock:
            return self.pathfinder.find_path(grid, start, goal)
```

### Option 2: Thread-Local Storage

```python
import threading

def worker():
    # Each thread has own pathfinder
    thread_local = threading.local()
    if not hasattr(thread_local, 'pathfinder'):
        thread_local.pathfinder = AStar()

    return thread_local.pathfinder.find_path(grid, start, goal)
```

### Option 3: Process Pool (No Shared State)

```python
from concurrent.futures import ProcessPoolExecutor

def find_path_process(grid_data, start, goal):
    # Grid is passed as data (not shared)
    grid = Grid.from_dict(grid_data)
    return find_path(grid, start, goal)

with ProcessPoolExecutor() as executor:
    # Each process has own copy
    results = executor.map(
        find_path_process,
        [grid_data] * len(pairs),
        starts,
        goals
    )
```

## Priority

**P1 - High Priority** for Waresim
- Waresim will use with 100 agents
- Multi-threading is natural for parallel agent updates
- Safety critical

**P2 - Medium Priority** for documentation
- Should be documented even if not thread-safe
- Users need to know limitations

## Labels

`documentation`, `thread-safety`, `concurrency`, `multi-threading`, `safety`

## Related Issues

- #005: Path serialization (state sharing between processes)
- #003: Warehouse simulation example (multi-agent scenario)
