# Warehouse Operations

## Overview

Warehouse operations encompass the work that agents perform: receiving goods, storing inventory, picking orders, packing, shipping, and handling returns. The **Fake WMS** generates tasks, and agents autonomously decide which tasks to perform and how.

## Fake WMS (Warehouse Management System)

### Role

The Fake WMS is a **simulated WMS** that generates realistic warehouse tasks. It emits tasks that agents receive in their personal queues, but agents are **not obligated** to perform them.

### Task Generation

The WMS generates different types of tasks:

```python
task = {
    'id': unique_id,
    'type': 'picking' | 'replenishment' | 'receiving' | 'shipping' | 'return',
    'priority': 0.0 to 1.0,
    'created_time': timestamp,
    'deadline': timestamp or None,
    'items': [item_ids],
    'from_location': (x, y, z) or None,
    'to_location': (x, y, z) or None,
    'requirements': {  # What's needed to complete
        'equipment': equipment_type or None,
        'capacity': weight_and_volume,
        'agent_type': agent_type or None
    }
}
```

### Task Types

#### 1. Picking Tasks

Retrieve items from storage to fulfill orders:

```python
{
    'type': 'picking',
    'items': [{'id': 'A', 'qty': 2, 'location': (x1, y1, z1)},
              {'id': 'B', 'qty': 1, 'location': (x2, y2, z2)}],
    'to_location': 'packing_station_3',
    'priority': 0.8
}
```

**Characteristics**:
- Multiple items may be picked in one task
- Items are spread across warehouse
- Delivered to packing station

**Agent autonomy**:
- Agent may group multiple picking tasks efficiently
- Agent may pick in optimal order (not WMS order)
- Agent may defer picking task for other work

#### 2. Replenishment Tasks

Restock shelves from reserve storage:

```python
{
    'type': 'replenishment',
    'items': [{'id': 'C', 'qty': 10}],
    'from_location': 'reserve_storage_R2',
    'to_location': 'shelf_A5_L2',
    'priority': 0.5
}
```

**Characteristics**:
- Often involves moving larger quantities
- May require equipment (pallet jack, forklift)
- Prevents stockouts in picking areas

**Agent autonomy**:
- Agent may prioritize preventive replenishment
- Agent may combine multiple replenishments
- Agent may ignore if not critical

#### 3. Receiving Tasks

Process incoming goods:

```python
{
    'type': 'receiving',
    'items': [{'id': 'D', 'qty': 100}],
    'from_location': 'dock_door_1',
    'to_location': 'storage_zone_S4',
    'priority': 0.7
}
```

**Characteristics**:
- Goods arrive at docks
- Must be moved to storage locations
- Time-sensitive (docks shouldn't be blocked)

**Agent autonomy**:
- Agent may choose optimal storage location
- Agent may prioritize based on item type
- Agent may coordinate with other agents

#### 4. Shipping Tasks

Prepare orders for shipment:

```python
{
    'type': 'shipping',
    'items': [packed_order_123],
    'from_location': 'packing_station_3',
    'to_location': 'dock_door_2',
    'priority': 0.9
}
```

**Characteristics**:
- High priority (customer orders)
- Time-sensitive (shipping deadlines)
- Final step in order fulfillment

**Agent autonomy**:
- Agent may choose which dock to use
- Agent may group multiple shipments
- Agent may optimize route

#### 5. Return Tasks

Process returned items:

```python
{
    'type': 'return',
    'items': [returned_item_456],
    'from_location': 'dock_door_3',
    'to_location': 'returns_processing',
    'priority': 0.4
}
```

**Characteristics**:
- Lower priority than orders
- Requires inspection and decision (restock? discard?)
- More complex decision-making

**Agent autonomy**:
- Agent may decide item disposition
- Agent may prioritize urgent returns
- Agent may defer during busy periods

### Task Prioritization

The WMS assigns priorities (0.0 to 1.0):

**Priority factors**:
- **Urgency**: Deadline proximity
- **Customer importance**: VIP orders
- **Backlog age**: How long has task been waiting?
- **Dependencies**: Other tasks waiting on this one

**Standard priorities**:
- Shipping: 0.8-1.0 (critical)
- Picking: 0.6-0.9 (important)
- Receiving: 0.5-0.7 (time-sensitive)
- Replenishment: 0.3-0.6 (preventive)
- Returns: 0.2-0.5 (deferable)

**Agent autonomy**: Agents may **ignore WMS priorities** entirely and make their own judgments.

## Order Lifecycle

### Order Decomposition

A customer order is broken into atomic tasks:

```
Customer Order #1234
├── Pick item A (location X1)
├── Pick item B (location X2)
├── Pick item C (location X3)
├── Pack items A+B+C (packing station 3)
└── Ship order #1234 (dock door 2)
```

**Each atomic task = independent WMS task**

**Rationale**: Fine-grained tasks enable flexible agent behavior. Different agents can handle different steps. Agents can optimize task sequences.

### Task Dependencies

Tasks may have dependencies:
- Shipping task waits until all picks complete
- Packing waits until all items picked
- Replenishment enables future picks

**Handling dependencies**:
- WMS includes dependency information in tasks
- Agents can see which tasks are blocked
- Agents may choose to unblock tasks (helpful behavior)

**Rationale**: Dependencies create coordination problems. Agents can learn to help by doing prerequisite tasks.

## Demand Patterns

### Temporal Variations

**Time-of-day patterns**:
- Morning peak: Receiving (overnight deliveries)
- Midday peak: Picking (orders accumulate)
- Afternoon peak: Shipping (meet deadlines)

**Day-of-week patterns**:
- Monday: High receiving (weekend deliveries)
- Tuesday-Thursday: Normal operations
- Friday: Urgent shipping (weekend delivery)
- Weekend: Low activity (or none)

**Seasonal patterns**:
- Holiday peaks: High volume, urgent orders
- Slow periods: Low volume, focus on organization

**Rationale**: Realistic demand creates temporal complexity. Agents can learn patterns and optimize accordingly.

### Random Events

**Demand spikes**:
- Sudden large order
- Batch of urgent orders
- Weather-driven surge

**Demand lulls**:
- Unexplained slow periods
- System downtime (simulated)
- Holiday closures

**Rationale**: Unpredictability forces agents to be adaptable, not just optimized for steady-state.

## Equipment Management

### Equipment Types

**Hand Truck**:
- Speed modifier: 0.8 (20% slower)
- Capacity modifier: 3× (3× more than by hand)
- For: Medium loads, manual transport

**Pallet Jack**:
- Speed modifier: 0.6 (40% slower)
- Capacity modifier: 10× (pallet loads)
- For: Pallet movement, short distances

**Forklift**:
- Speed modifier: 0.4 (60% slower)
- Capacity modifier: 50× (heavy loads)
- For: Heavy lifting, high shelves

**Scanner**:
- Speed modifier: 1.2 (20% faster for task completion)
- Capacity modifier: 1× (no change)
- For: Faster picking/verification

### Equipment Lifecycle

```python
equipment = {
    'id': 'forklift_01',
    'type': 'forklift',
    'location': (x, y, z),
    'available': True,
    'battery': 0.85,  # Decays with use
    'condition': 0.95  # Degrades with age
}
```

**Battery management**:
- Battery depletes with use (faster with heavy loads)
- Below 20% → must recharge
- Recharging takes time (creates downtime)

**Maintenance**:
- Equipment condition degrades slowly
- Poor condition → slower operation
- Breakdowns possible (random events)

**Rationale**: Equipment is a scarce resource. Contention creates coordination challenges. Battery/maintenance creates temporal constraints.

## Work Zones

### Zone Types

**Receiving Zone**:
- Dock doors, incoming goods
- Primary agents: Receivers
- Equipment: Pallet jacks, forklifts

**Storage Zone**:
- Reserve storage, bulk items
- Primary agents: Forklift operators
- Equipment: Forklifts

**Picking Zone**:
- Order fulfillment, fast-moving items
- Primary agents: Pickers
- Equipment: Hand trucks, scanners

**Packing Zone**:
- Workstations, packaging supplies
- Primary agents: Packers
- Equipment: Scanners

**Shipping Zone**:
- Dock doors, outbound shipments
- Primary agents: Shipping agents
- Equipment: Pallet jacks

**Returns Zone**:
- Inspection, disposition
- Primary agents: Return handlers
- Equipment: Varied

### Zone Specialization

Agents may develop zone preferences:
- "I usually work in picking zone"
- "I'm familiar with storage zone R2"

**Rationale**: Zone specialization is realistic. Agents become experts in specific areas. This creates natural division of labor.

## Performance Metrics

### Task-Level Metrics

- **Task completion time**: From assignment to done
- **Task wait time**: From creation to assignment
- **Task abandonment rate**: Tasks abandoned vs completed

### Agent-Level Metrics

- **Tasks per hour**: Individual productivity
- **Distance traveled**: Efficiency metric
- **Equipment utilization**: Time with equipment vs without
- **Break time**: Rest vs work balance

### Warehouse-Level Metrics

- **Orders per day**: Primary metric
- **Order cycle time**: From order to shipped
- **Backlog size**: Uncompleted tasks
- **Agent utilization**: % of agents working
- **Equipment utilization**: % of equipment in use

**Rationale**: Metrics drive learning. Agents optimize what's measured. Careful metric design aligns individual and global goals.
