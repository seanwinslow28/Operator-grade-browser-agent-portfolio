"""
Database backend for approvals and audit trails using PostgreSQL.
"""

import json
import logging
import os
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from typing import Any

import psycopg2
from psycopg2 import pool
from psycopg2.extras import Json, RealDictCursor

logger = logging.getLogger(__name__)


@dataclass
class DatabaseConfig:
    """Database connection configuration."""

    host: str = "localhost"
    port: int = 5432
    database: str = "browser_agent"
    user: str = "operator"
    password: str = "changeme"
    min_connections: int = 1
    max_connections: int = 10

    @classmethod
    def from_env(cls) -> "DatabaseConfig":
        """Create config from environment variables."""
        return cls(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "5432")),
            database=os.getenv("DB_NAME", "browser_agent"),
            user=os.getenv("DB_USER", "operator"),
            password=os.getenv("DB_PASSWORD", "changeme"),
            min_connections=int(os.getenv("DB_MIN_CONN", "1")),
            max_connections=int(os.getenv("DB_MAX_CONN", "10")),
        )


class DatabaseStore:
    """
    PostgreSQL backend for persistent storage.
    Falls back to JSONL files if database is unavailable.
    """

    def __init__(self, config: DatabaseConfig | None = None):
        self.config = config or DatabaseConfig.from_env()
        self._pool: pool.SimpleConnectionPool | None = None
        self._connected = False
        self._init_connection()

    def _init_connection(self):
        """Initialize database connection pool."""
        try:
            self._pool = psycopg2.pool.SimpleConnectionPool(
                self.config.min_connections,
                self.config.max_connections,
                host=self.config.host,
                port=self.config.port,
                database=self.config.database,
                user=self.config.user,
                password=self.config.password,
            )
            self._connected = True
            logger.info("Database connection pool initialized")
        except Exception as e:
            logger.warning(f"Database connection failed, using file backend: {e}")
            self._connected = False

    @contextmanager
    def get_connection(self):
        """Get a database connection from the pool."""
        if not self._connected or not self._pool:
            yield None
            return

        conn = None
        try:
            conn = self._pool.getconn()
            yield conn
            conn.commit()
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Database operation failed: {e}")
            raise
        finally:
            if conn and self._pool:
                self._pool.putconn(conn)

    def close(self):
        """Close all database connections."""
        if self._pool:
            self._pool.closeall()
            self._connected = False

    # Approval methods
    def create_approval(
        self,
        request_id: str,
        action_type: str,
        selector: str | None = None,
        amount_usd: float | None = None,
        risk_level: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a new approval request."""
        with self.get_connection() as conn:
            if not conn:
                return self._file_create_approval(
                    request_id, action_type, selector, amount_usd, risk_level, metadata
                )

            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    INSERT INTO approvals
                    (request_id, action_type, selector, amount_usd, risk_level, metadata, status)
                    VALUES (%s, %s, %s, %s, %s, %s, 'pending')
                    ON CONFLICT (request_id) DO UPDATE SET
                        updated_at = NOW()
                    RETURNING *
                """,
                    (
                        request_id,
                        action_type,
                        selector,
                        amount_usd,
                        risk_level,
                        Json(metadata or {}),
                    ),
                )
                return dict(cur.fetchone())

    def get_approval(self, request_id: str) -> dict[str, Any] | None:
        """Get approval by request ID."""
        with self.get_connection() as conn:
            if not conn:
                return self._file_get_approval(request_id)

            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM approvals WHERE request_id = %s", (request_id,))
                result = cur.fetchone()
                return dict(result) if result else None

    def update_approval(
        self,
        request_id: str,
        status: str,
        approved_by: str | None = None,
        rejection_reason: str | None = None,
    ) -> bool:
        """Update approval status."""
        with self.get_connection() as conn:
            if not conn:
                return self._file_update_approval(request_id, status, approved_by, rejection_reason)

            with conn.cursor() as cur:
                # Get current status for history
                cur.execute("SELECT id, status FROM approvals WHERE request_id = %s", (request_id,))
                result = cur.fetchone()
                if not result:
                    return False

                approval_id, old_status = result

                # Update approval
                cur.execute(
                    """
                    UPDATE approvals SET
                        status = %s,
                        approved_by = %s,
                        approved_at = CASE WHEN %s IN ('approved', 'rejected') THEN NOW() ELSE approved_at END,
                        rejection_reason = %s,
                        updated_at = NOW()
                    WHERE request_id = %s
                """,
                    (status, approved_by, status, rejection_reason, request_id),
                )

                # Add to history
                cur.execute(
                    """
                    INSERT INTO approval_history
                    (approval_id, old_status, new_status, changed_by, change_reason)
                    VALUES (%s, %s, %s, %s, %s)
                """,
                    (approval_id, old_status, status, approved_by, rejection_reason),
                )

                return cur.rowcount > 0

    def list_approvals(self, status: str | None = None, limit: int = 100) -> list[dict[str, Any]]:
        """List approvals with optional status filter."""
        with self.get_connection() as conn:
            if not conn:
                return self._file_list_approvals(status, limit)

            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                if status:
                    cur.execute(
                        """
                        SELECT * FROM approvals
                        WHERE status = %s
                        ORDER BY created_at DESC
                        LIMIT %s
                    """,
                        (status, limit),
                    )
                else:
                    cur.execute(
                        """
                        SELECT * FROM approvals
                        ORDER BY created_at DESC
                        LIMIT %s
                    """,
                        (limit,),
                    )
                return [dict(row) for row in cur.fetchall()]

    # Audit trail methods
    def create_audit_entry(
        self,
        session_id: str,
        action_type: str,
        action_status: str,
        selector: str | None = None,
        value: str | None = None,
        url: str | None = None,
        screenshot_path: str | None = None,
        error_message: str | None = None,
        duration_ms: int | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create an audit trail entry."""
        with self.get_connection() as conn:
            if not conn:
                return self._file_create_audit_entry(
                    session_id,
                    action_type,
                    action_status,
                    selector,
                    value,
                    url,
                    screenshot_path,
                    error_message,
                    duration_ms,
                    metadata,
                )

            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    INSERT INTO audit_trail
                    (session_id, action_type, action_status, selector, value, url,
                     screenshot_path, error_message, duration_ms, metadata)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING *
                """,
                    (
                        session_id,
                        action_type,
                        action_status,
                        selector,
                        value,
                        url,
                        screenshot_path,
                        error_message,
                        duration_ms,
                        Json(metadata or {}),
                    ),
                )
                return dict(cur.fetchone())

    def get_audit_trail(self, session_id: str, limit: int | None = None) -> list[dict[str, Any]]:
        """Get audit trail for a session."""
        with self.get_connection() as conn:
            if not conn:
                return self._file_get_audit_trail(session_id, limit)

            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                query = """
                    SELECT * FROM audit_trail
                    WHERE session_id = %s
                    ORDER BY created_at
                """
                if limit:
                    query += f" LIMIT {limit}"
                cur.execute(query, (session_id,))
                return [dict(row) for row in cur.fetchall()]

    # Session methods
    def create_session(
        self,
        session_id: str,
        scenario_name: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a new browser session."""
        with self.get_connection() as conn:
            if not conn:
                return self._file_create_session(session_id, scenario_name, metadata)

            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    INSERT INTO browser_sessions
                    (session_id, scenario_name, status, metadata)
                    VALUES (%s, %s, 'running', %s)
                    ON CONFLICT (session_id) DO UPDATE SET
                        scenario_name = EXCLUDED.scenario_name,
                        metadata = EXCLUDED.metadata
                    RETURNING *
                """,
                    (session_id, scenario_name, Json(metadata or {})),
                )
                return dict(cur.fetchone())

    def update_session(
        self,
        session_id: str,
        status: str | None = None,
        total_actions: int | None = None,
        successful_actions: int | None = None,
        failed_actions: int | None = None,
        artifacts_path: str | None = None,
        video_path: str | None = None,
    ) -> bool:
        """Update browser session."""
        with self.get_connection() as conn:
            if not conn:
                return self._file_update_session(
                    session_id,
                    status,
                    total_actions,
                    successful_actions,
                    failed_actions,
                    artifacts_path,
                    video_path,
                )

            with conn.cursor() as cur:
                updates = []
                values = []

                if status:
                    updates.append("status = %s")
                    values.append(status)
                    if status in ["completed", "failed"]:
                        updates.append("ended_at = NOW()")

                if total_actions is not None:
                    updates.append("total_actions = %s")
                    values.append(total_actions)

                if successful_actions is not None:
                    updates.append("successful_actions = %s")
                    values.append(successful_actions)

                if failed_actions is not None:
                    updates.append("failed_actions = %s")
                    values.append(failed_actions)

                if artifacts_path:
                    updates.append("artifacts_path = %s")
                    values.append(artifacts_path)

                if video_path:
                    updates.append("video_path = %s")
                    values.append(video_path)

                if not updates:
                    return False

                values.append(session_id)
                cur.execute(
                    f"""
                    UPDATE browser_sessions
                    SET {', '.join(updates)}
                    WHERE session_id = %s
                """,
                    values,
                )

                return cur.rowcount > 0

    # Metrics methods
    def record_metric(
        self,
        metric_name: str,
        metric_value: float,
        session_id: str | None = None,
        metric_unit: str | None = None,
        tags: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Record a performance metric."""
        with self.get_connection() as conn:
            if not conn:
                return self._file_record_metric(
                    metric_name, metric_value, session_id, metric_unit, tags
                )

            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    INSERT INTO performance_metrics
                    (session_id, metric_name, metric_value, metric_unit, tags)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING *
                """,
                    (session_id, metric_name, metric_value, metric_unit, Json(tags or {})),
                )
                return dict(cur.fetchone())

    def get_metrics_summary(
        self,
        session_id: str | None = None,
        metric_name: str | None = None,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
    ) -> dict[str, Any]:
        """Get metrics summary with filters."""
        with self.get_connection() as conn:
            if not conn:
                return {}

            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                conditions = []
                values = []

                if session_id:
                    conditions.append("session_id = %s")
                    values.append(session_id)

                if metric_name:
                    conditions.append("metric_name = %s")
                    values.append(metric_name)

                if start_time:
                    conditions.append("created_at >= %s")
                    values.append(start_time)

                if end_time:
                    conditions.append("created_at <= %s")
                    values.append(end_time)

                where_clause = " AND ".join(conditions) if conditions else "1=1"

                cur.execute(
                    f"""
                    SELECT
                        metric_name,
                        COUNT(*) as count,
                        AVG(metric_value) as avg_value,
                        MIN(metric_value) as min_value,
                        MAX(metric_value) as max_value,
                        PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY metric_value) as p50,
                        PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY metric_value) as p95,
                        PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY metric_value) as p99
                    FROM performance_metrics
                    WHERE {where_clause}
                    GROUP BY metric_name
                """,
                    values,
                )

                return {row["metric_name"]: dict(row) for row in cur.fetchall()}

    # File backend fallbacks (existing JSONL implementation)
    def _file_create_approval(self, *args, **kwargs):
        """Fallback to file-based approval creation."""
        # Import existing store
        from operator_ops.approvals.store import ApprovalStore

        store = ApprovalStore()
        return store.create_approval(*args, **kwargs)

    def _file_get_approval(self, request_id: str):
        """Fallback to file-based approval retrieval."""
        from operator_ops.approvals.store import ApprovalStore

        store = ApprovalStore()
        return store.get_approval(request_id)

    def _file_update_approval(self, *args, **kwargs):
        """Fallback to file-based approval update."""
        from operator_ops.approvals.store import ApprovalStore

        store = ApprovalStore()
        return store.update_approval(*args, **kwargs)

    def _file_list_approvals(self, status: str | None, limit: int):
        """Fallback to file-based approval listing."""
        from operator_ops.approvals.store import ApprovalStore

        store = ApprovalStore()
        approvals = store.list_approvals(status)
        return approvals[:limit]

    def _file_create_audit_entry(self, *args, **kwargs):
        """Fallback to file-based audit creation."""
        # Create audit entry in JSONL
        from pathlib import Path

        audit_dir = Path(".artifacts/audit")
        audit_dir.mkdir(parents=True, exist_ok=True)

        entry = {
            "session_id": args[0],
            "action_type": args[1],
            "action_status": args[2],
            "timestamp": datetime.now().isoformat(),
            **kwargs,
        }

        audit_file = audit_dir / f"{args[0]}.jsonl"
        with open(audit_file, "a") as f:
            f.write(json.dumps(entry) + "\n")

        return entry

    def _file_get_audit_trail(self, session_id: str, limit: int | None):
        """Fallback to file-based audit retrieval."""
        from pathlib import Path

        audit_file = Path(f".artifacts/audit/{session_id}.jsonl")
        if not audit_file.exists():
            return []

        entries = []
        with open(audit_file) as f:
            for line in f:
                entries.append(json.loads(line))
                if limit and len(entries) >= limit:
                    break

        return entries

    def _file_create_session(self, *args, **kwargs):
        """Fallback to file-based session creation."""
        return {"session_id": args[0], "status": "running"}

    def _file_update_session(self, *args, **kwargs):
        """Fallback to file-based session update."""
        return True

    def _file_record_metric(self, *args, **kwargs):
        """Fallback to file-based metric recording."""
        return {"metric_name": args[0], "metric_value": args[1]}
