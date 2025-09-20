# src/operator_ops/evals/check_gates.py
"""Check metrics against quality gates."""

import json
from pathlib import Path
from typing import Any

import typer
import yaml

app = typer.Typer()


def load_gates(gates_path: str) -> dict[str, Any]:
    """Load gates configuration from YAML."""
    with open(gates_path) as f:
        return yaml.safe_load(f)


def check_metric_against_gate(metric_value: float, gate_value: float, metric_name: str) -> bool:
    """Check if a metric passes its gate threshold."""
    # For error rates and costs, lower is better
    if "error" in metric_name or "cost" in metric_name or "latency" in metric_name:
        return metric_value <= gate_value
    # For most metrics, higher is better
    return metric_value >= gate_value


@app.command()
def main(
    metrics: str = typer.Option(".artifacts/metrics.json", help="Path to metrics JSON"),
    gates: str = typer.Option(
        "src/operator_ops/evals/offline/gates.yaml", help="Path to gates YAML"
    ),
):
    """Check if metrics pass quality gates."""
    # Load metrics
    if not Path(metrics).exists():
        print(f"❌ Metrics file not found: {metrics}")
        raise typer.Exit(code=1)

    with open(metrics) as f:
        metrics_data = json.load(f)

    # Load gates
    if not Path(gates).exists():
        print(f"❌ Gates file not found: {gates}")
        raise typer.Exit(code=1)

    gates_data = load_gates(gates)

    # Check each metric against its gate
    all_passed = True
    results = []

    # Flatten nested gates structure
    all_gates = {}
    for category in gates_data.values():
        if isinstance(category, dict):
            all_gates.update(category)

    for metric_name, gate_value in all_gates.items():
        if metric_name in metrics_data:
            metric_value = metrics_data[metric_name]
            passed = check_metric_against_gate(metric_value, gate_value, metric_name)

            status = "✅" if passed else "❌"
            results.append(f"{status} {metric_name}: {metric_value} (gate: {gate_value})")

            if not passed:
                all_passed = False
        else:
            print(f"⚠️  {metric_name}: not found in metrics (gate: {gate_value})")

    # Print results
    print("\nGate Check Results:")
    print("=" * 50)
    for result in results:
        print(result)

    if all_passed:
        print("\n✅ All gates passed!")
        raise typer.Exit(code=0)
    else:
        print("\n❌ Some gates failed!")
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
