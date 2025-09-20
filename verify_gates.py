#!/usr/bin/env python
"""
Verify evaluation gates with latest metrics.
"""

import json
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))


def test_gates():
    """Test if current metrics pass the tightened gates."""
    print("=" * 50)
    print("Testing Tightened Evaluation Gates")
    print("=" * 50)

    # Load metrics
    metrics_file = Path(".artifacts/metrics.json")
    with open(metrics_file) as f:
        metrics = json.load(f)

    print("\nCurrent Metrics:")
    print(f"  groundedness: {metrics.get('groundedness', 0)}")
    print(f"  answer_relevance: {metrics.get('answer_relevance', 0)}")
    print(f"  tool_precision: {metrics.get('tool_precision', 0)}")
    print(f"  tool_recall: {metrics.get('tool_recall', 0)}")
    print(f"  latency_p95_ms: {metrics.get('latency_p95_ms', 0)}")
    print(f"  cost_per_task_usd: {metrics.get('cost_per_task_usd', 0)}")
    print(f"  tool_error_rate: {metrics.get('tool_error_rate', 0)}")

    # Load gates
    from operator_ops.evals.check_gates import check_gates, load_gates

    gates = load_gates()
    print("\nTightened Gates:")
    print("  Quality:")
    for k, v in gates.get("quality", {}).items():
        print(f"    {k}: >= {v}")
    print("  Performance:")
    for k, v in gates.get("performance", {}).items():
        print(f"    {k}: <= {v}")
    print("  Reliability:")
    for k, v in gates.get("reliability", {}).items():
        print(f"    {k}: <= {v}")

    # Check gates
    print("\nChecking gates...")
    passed, failed = check_gates(metrics, gates)

    print(f"\n✅ Passed: {len(passed)} metrics")
    for metric in passed:
        print(f"  - {metric}")

    if failed:
        print(f"\n❌ Failed: {len(failed)} metrics")
        for metric, details in failed:
            print(f"  - {metric}: {details}")

    print("\n" + "=" * 50)
    if not failed:
        print("✅ ALL GATES PASSED with tightened thresholds!")
    else:
        print(f"❌ {len(failed)} gates failed")
    print("=" * 50)

    return len(failed) == 0


if __name__ == "__main__":
    success = test_gates()
    sys.exit(0 if success else 1)
