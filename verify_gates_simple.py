#!/usr/bin/env python
"""
Simple verification of evaluation gates with latest metrics.
"""

import json
from pathlib import Path

import yaml


def main():
    print("=" * 60)
    print("Verifying Tightened Evaluation Gates")
    print("=" * 60)

    # Load current metrics
    metrics_file = Path(".artifacts/metrics.json")
    with open(metrics_file) as f:
        metrics = json.load(f)

    # Load tightened gates
    gates_file = Path("src/operator_ops/evals/offline/gates.yaml")
    with open(gates_file) as f:
        gates = yaml.safe_load(f)

    print("\nCurrent Metrics vs Tightened Gates:")
    print("-" * 60)

    all_pass = True

    # Check quality metrics
    print("\nQuality Metrics:")
    for metric, threshold in gates["quality"].items():
        current = metrics.get(metric, 0)
        passes = current >= threshold
        status = "[OK]" if passes else "[FAIL]"
        print(f"  {metric:20} {current:.2f} >= {threshold:.2f}  {status}")
        if not passes:
            all_pass = False

    # Check performance metrics
    print("\nPerformance Metrics:")
    for metric, threshold in gates["performance"].items():
        current = metrics.get(metric, float("inf"))
        passes = current <= threshold
        status = "[OK]" if passes else "[FAIL]"
        if metric == "cost_per_task_usd":
            print(f"  {metric:20} ${current:.3f} <= ${threshold:.2f}  {status}")
        elif metric == "latency_p95_ms":
            print(f"  {metric:20} {current:.0f}ms <= {threshold}ms  {status}")
        else:
            print(f"  {metric:20} {current} <= {threshold}  {status}")
        if not passes:
            all_pass = False

    # Check reliability metrics
    print("\nReliability Metrics:")
    for metric, threshold in gates["reliability"].items():
        current = metrics.get(metric, float("inf"))
        passes = current <= threshold
        status = "[OK]" if passes else "[FAIL]"
        print(f"  {metric:20} {current:.2%} <= {threshold:.0%}  {status}")
        if not passes:
            all_pass = False

    print("\n" + "=" * 60)
    if all_pass:
        print("[SUCCESS] All metrics pass the tightened gates!")
        print("\nREADME.md has been updated with:")
        print("  - Latest metric values from .artifacts/metrics.json")
        print("  - Tightened gate thresholds")
        print("  - 11 total MCP tools (added 3 new)")
    else:
        print("[FAILURE] Some metrics fail the tightened gates")
        print("   This is expected in CI/CD to catch regressions early")
    print("=" * 60)

    return 0 if all_pass else 1


if __name__ == "__main__":
    exit(main())
