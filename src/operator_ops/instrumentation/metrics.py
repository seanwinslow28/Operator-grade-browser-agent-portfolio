"""
Performance metrics collection and monitoring.
"""

import json
import statistics
import threading
import time
from collections import defaultdict, deque
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class MetricPoint:
    """Single metric measurement."""

    name: str
    value: float
    timestamp: datetime
    tags: dict[str, str] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class PerformanceMetrics:
    """Aggregated performance metrics."""

    action_latencies: dict[str, list[float]] = field(default_factory=lambda: defaultdict(list))
    error_counts: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    success_counts: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    memory_usage: list[float] = field(default_factory=list)
    cpu_usage: list[float] = field(default_factory=list)
    custom_metrics: dict[str, list[float]] = field(default_factory=lambda: defaultdict(list))

    def get_summary(self) -> dict[str, Any]:
        """Get summary statistics."""
        summary = {}

        # Latency percentiles
        for action, latencies in self.action_latencies.items():
            if latencies:
                summary[f"{action}_p50"] = statistics.median(latencies)
                summary[f"{action}_p95"] = self._percentile(latencies, 95)
                summary[f"{action}_p99"] = self._percentile(latencies, 99)
                summary[f"{action}_mean"] = statistics.mean(latencies)

        # Success rates
        for action in set(self.success_counts.keys()) | set(self.error_counts.keys()):
            total = self.success_counts[action] + self.error_counts[action]
            if total > 0:
                summary[f"{action}_success_rate"] = self.success_counts[action] / total

        # Resource usage
        if self.memory_usage:
            summary["memory_mb_p95"] = self._percentile(self.memory_usage, 95)
        if self.cpu_usage:
            summary["cpu_percent_p95"] = self._percentile(self.cpu_usage, 95)

        # Custom metrics
        for metric_name, values in self.custom_metrics.items():
            if values:
                summary[f"{metric_name}_mean"] = statistics.mean(values)
                summary[f"{metric_name}_p95"] = self._percentile(values, 95)

        return summary

    @staticmethod
    def _percentile(data: list[float], percentile: int) -> float:
        """Calculate percentile."""
        if not data:
            return 0.0
        size = len(data)
        sorted_data = sorted(data)
        index = int(size * percentile / 100)
        if index >= size:
            index = size - 1
        return sorted_data[index]


class MetricsCollector:
    """
    Thread-safe metrics collector with buffering and persistence.
    """

    def __init__(
        self, buffer_size: int = 1000, flush_interval: float = 60.0, output_dir: Path | None = None
    ):
        self.buffer_size = buffer_size
        self.flush_interval = flush_interval
        self.output_dir = output_dir or Path(".artifacts/metrics")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self._buffer: deque = deque(maxlen=buffer_size)
        self._metrics = PerformanceMetrics()
        self._lock = threading.Lock()
        self._start_time = time.time()
        self._last_flush = time.time()

    def record_action(
        self,
        action_name: str,
        duration_ms: float,
        success: bool,
        metadata: dict[str, Any] | None = None,
    ):
        """Record a browser action metric."""
        with self._lock:
            if success:
                self._metrics.success_counts[action_name] += 1
                self._metrics.action_latencies[action_name].append(duration_ms)
            else:
                self._metrics.error_counts[action_name] += 1

            metric = MetricPoint(
                name=f"action.{action_name}",
                value=duration_ms,
                timestamp=datetime.now(),
                tags={"success": str(success)},
                metadata=metadata or {},
            )
            self._buffer.append(metric)
            self._check_flush()

    def record_custom(
        self,
        name: str,
        value: float,
        tags: dict[str, str] | None = None,
        metadata: dict[str, Any] | None = None,
    ):
        """Record a custom metric."""
        with self._lock:
            self._metrics.custom_metrics[name].append(value)
            metric = MetricPoint(
                name=name,
                value=value,
                timestamp=datetime.now(),
                tags=tags or {},
                metadata=metadata or {},
            )
            self._buffer.append(metric)
            self._check_flush()

    def record_resource_usage(self, memory_mb: float, cpu_percent: float):
        """Record resource usage metrics."""
        with self._lock:
            self._metrics.memory_usage.append(memory_mb)
            self._metrics.cpu_usage.append(cpu_percent)

    @contextmanager
    def measure(self, action_name: str, metadata: dict[str, Any] | None = None):
        """Context manager for measuring action duration."""
        start = time.perf_counter()
        success = False
        error = None

        try:
            yield
            success = True
        except Exception as e:
            error = str(e)
            raise
        finally:
            duration_ms = (time.perf_counter() - start) * 1000
            final_metadata = metadata or {}
            if error:
                final_metadata["error"] = error
            self.record_action(action_name, duration_ms, success, final_metadata)

    def get_summary(self) -> dict[str, Any]:
        """Get current metrics summary."""
        with self._lock:
            summary = self._metrics.get_summary()
            summary["uptime_seconds"] = time.time() - self._start_time
            summary["total_metrics"] = len(self._buffer)
            return summary

    def flush(self):
        """Flush metrics buffer to disk."""
        with self._lock:
            if not self._buffer:
                return

            # Write buffer to JSONL file
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = self.output_dir / f"metrics_{timestamp}.jsonl"

            with open(output_file, "w") as f:
                for metric in self._buffer:
                    f.write(json.dumps(asdict(metric), default=str) + "\n")

            # Write summary
            summary_file = self.output_dir / "summary.json"
            with open(summary_file, "w") as f:
                json.dump(self.get_summary(), f, indent=2)

            self._buffer.clear()
            self._last_flush = time.time()

    def _check_flush(self):
        """Check if flush is needed."""
        if time.time() - self._last_flush >= self.flush_interval:
            self.flush()


# Global metrics collector instance
_collector: MetricsCollector | None = None


def get_collector() -> MetricsCollector:
    """Get or create global metrics collector."""
    global _collector
    if _collector is None:
        _collector = MetricsCollector()
    return _collector


def record_action(
    action_name: str, duration_ms: float, success: bool, metadata: dict[str, Any] | None = None
):
    """Record action metric using global collector."""
    get_collector().record_action(action_name, duration_ms, success, metadata)


def record_custom(
    name: str,
    value: float,
    tags: dict[str, str] | None = None,
    metadata: dict[str, Any] | None = None,
):
    """Record custom metric using global collector."""
    get_collector().record_custom(name, value, tags, metadata)


@contextmanager
def measure(action_name: str, metadata: dict[str, Any] | None = None):
    """Measure action duration using global collector."""
    with get_collector().measure(action_name, metadata):
        yield


def get_metrics_summary() -> dict[str, Any]:
    """Get metrics summary from global collector."""
    return get_collector().get_summary()


def flush_metrics():
    """Flush metrics from global collector."""
    get_collector().flush()
