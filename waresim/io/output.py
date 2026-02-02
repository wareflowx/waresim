"""Output utilities for simulation results."""

import csv
from typing import Dict, Any
from pathlib import Path


def save_metrics_to_csv(metrics: Dict[str, Any], filename: str) -> None:
    """Save simulation metrics to a CSV file.

    Args:
        metrics: Dictionary of metrics from simulation.get_metrics()
        filename: Output CSV file path
    """
    # Ensure directory exists
    filepath = Path(filename)
    filepath.parent.mkdir(parents=True, exist_ok=True)

    with open(filename, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=metrics.keys())
        writer.writeheader()
        writer.writerow(metrics)


def print_metrics(metrics: Dict[str, Any]) -> None:
    """Print simulation metrics to console.

    Args:
        metrics: Dictionary of metrics from simulation.get_metrics()
    """
    print(f"Completed: {metrics['tasks_completed']}/{metrics['tasks_total']} ({metrics['completion_rate']:.1%})")
    print(f"Distance: {metrics['total_distance']:.1f}m")
    print(f"Time: {metrics['total_time']:.1f}s")
