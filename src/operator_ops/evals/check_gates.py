from __future__ import annotations
import argparse, json, yaml, sys

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--metrics", required=True)
    p.add_argument("--gates", required=True)
    a = p.parse_args()

    metrics = json.load(open(a.metrics))
    gates = yaml.safe_load(open(a.gates))

    failures = []

    def ge(section, name):
        if metrics.get(name, 0) < gates[section][name]:
            failures.append(f"{name}: {metrics.get(name):.3f} < {gates[section][name]:.3f}")
    def le(section, name):
        if metrics.get(name, 10**9) > gates[section][name]:
            failures.append(f"{name}: {metrics.get(name):.1f} > {gates[section][name]:.1f}")

    ge("quality","groundedness")
    ge("quality","answer_relevance")
    ge("quality","tool_precision")
    ge("quality","tool_recall")

    le("performance","latency_p95_ms")
    le("performance","cost_per_task_usd")

    if metrics.get("tool_error_rate", 1.0) > gates["reliability"]["tool_error_rate"]:
        failures.append("tool_error_rate too high")

    if failures:
        print("EVAL GATES FAILED:")
        for f in failures: print(" -", f)
        sys.exit(1)
    print("All eval gates passed ✔")

if __name__ == "__main__":
    main()
