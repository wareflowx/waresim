# Environment

## Overview

The warehouse environment is a **3D spatial representation** using a **Grid 3D** structure. It provides a realistic physical space where agents move, interact with objects, and perform tasks. The environment has no visual rendering—it is purely data-driven.

## Spatial Structure: 3D Grid

### Why Grid 3D?

**Choice**: 3D Grid with metadata per cell

**Rationale**:
- **Natural fit**: Warehouses are naturally structured in rows/aisles/levels
- **Simple**: Easy to implement and understand
- **Efficient**: For 100 agents, performance is excellent
- **Fast queries**: Neighborhood checks are trivial (check adjacent cells)
- **Collision handling**: One cell = one occupant (simple boolean check)
- **Memory manageable**: Even large warehouses (1000×1000×10) use sparse storage

### Cell Structure

Each grid cell contains metadata:

```python
cell = {
    'type': 'aisle' | 'shelf' | 'wall' | 'door' | 'workstation' | 'charging_station',
    'occupant': agent_id or None,           # Who is currently here
    'capacity': int,                        # How many agents/items can occupy
    'items': {                              # Physical inventory in this cell
        'product_id': quantity,             # Stock levels
        'ABC123': 3,                        # 3 units of product ABC
        'DEF456': 7                         # 7 units of product DEF
    },
    'zone_id': 'picking' | 'receiving' | 'shipping' | 'storage',
    'equipment': equipment_id or None       # Equipment located here (if any)
}
```

**Physical Inventory**:
- Each shelf cell physically contains items
- Stock counts decrement when agents pick items
- Stockouts occur when agents try to pick from empty cells
- Realistic inventory management

### Warehouse Layouts

Layouts are **parameterically generated** and can be **saved/loaded** as JSON:

```python
warehouse = WarehouseGenerator(
    width=50,           # meters
    length=100,         # meters
    height=10,          # meters
    n_aisles=8,
    n_shelves_per_aisle=12,
    shelf_levels=3,
    zones=['receiving', 'picking', 'packing', 'shipping']
)
```

**Predefined layouts** for testing:
- `small_warehouse.json`: 20×50m, 4 aisles
- `standard_warehouse.json`: 50×100m, 8 aisles
- `large_warehouse.json`: 100×200m, 16 aisles
- `ecommerce_warehouse.json`: Many small picking zones
- `industrial_warehouse.json`: Pallet zones, forklifts

**Rationale**: Reproducible testing with diverse layouts. Agents can be tested across different warehouse configurations to discover generalizable vs layout-specific behaviors.

## Physical Simulation

### Movement

**Realistic physics** apply:
- **Speed limits**: Each agent/equipment has maximum speed
- **Acceleration/Deceleration**: Agents don't change velocity instantly
- **Path traversal**: Moving through a cell takes time based on speed and distance
- **Equipment modifiers**: Forklifts are slower but carry more

**No teleportation**: Agents move continuously through space with realistic traversal times.

**Rationale**: Creates realistic trade-offs. Distance matters, speed matters, equipment choices matter. Time becomes a genuine constraint.

### Collision Detection

**Local detection with first-come-first-served**:
- Each agent checks adjacent cells before moving
- Agents reserve cells they're moving toward
- First agent to reserve a cell gets it (first-come-first-served)
- Other agents must wait or find alternative paths
- Simple but realistic for warehouse scale

**No complex collision prediction**: Agents don't predict future collisions, they react to current state.

**Rationale**: Simple implementation, sufficient for 100 agents. Creates natural contention and queuing behaviors. First-come-first-served is fair and creates predictable patterns.

### Zones and Areas

The warehouse is divided into functional zones:
- **Receiving**: Where goods enter
- **Storage**: Long-term inventory storage
- **Picking**: Areas where order fulfillment occurs
- **Packing**: Where orders are packaged
- **Shipping**: Where goods leave
- **Charging Stations**: Where vehicles recharge
- **Break Areas**: Where agents rest

**Rationale**: Realistic warehouse layout. Different zones have different priorities, traffic patterns, and agent preferences.

## Time

### Continuous Time

**Choice**: Continuous time (not discrete ticks)

**How it works**:
- Each agent has its own internal clock
- Agents can act at any moment, not synchronized
- Events happen at precise timestamps
- Time is a float, not an integer

**Rationale**: More realistic. Real warehouses don't operate in synchronized ticks. Natural variation and asynchrony create richer behaviors.

### Time Scale

**Default ratio**: 1 second real time = 1 minute simulated time (60× acceleration)

**Adjustable**: Ratio can be increased for faster simulation

**Implication**: One simulated day = 24 seconds real time (at default). One simulated year = ~2.5 hours real time.

### Events

Events occur at specific timestamps:
- Task assignments
- Agent arrivals/departures
- Equipment breakdowns
- Inventory changes
- Urgent orders

**Rationale**: Continuous time enables accurate modeling of time-dependent phenomena (rush hours, shift changes, peak periods).

## Random Events

### Realistic Disruptions

The simulation includes random events that force agent adaptation:

**Equipment Failures**:
- Forklift breakdown
- Scanner malfunction
- Conveyor belt stoppage

**Inventory Issues**:
- Stock mismatch (expected item not found)
- Damaged goods
- Wrong delivery

**Demand Variations**:
- Urgent orders (priority tasks)
- Volume spikes (peak season)
- Lulls in demand

**Environmental Factors**:
- Blocked aisle (spill, maintenance)
- Temporary zone closure
- Weather effects (if applicable)

**Rationale**: Real warehouses are unpredictable. Agents must learn to handle disruptions, not just optimize for steady-state. Resilience is as important as efficiency.

## Equipment Distribution

Equipment is **location-based** and **scarce**:

```python
equipment = {
    'id': 'forklift_01',
    'type': 'forklift',
    'location': (x, y, z),
    'available': True or False,  # In use by another agent?
    'battery': 0.85
}
```

**Contention dynamics**:
- Multiple agents may want the same equipment
- First-come-first-served or priority-based access
- Agents learn to anticipate equipment availability
- Creates natural coordination problems

**Rationale**: Real warehouses have limited equipment. Contention creates social dynamics, negotiation behaviors, and scheduling optimization opportunities.
