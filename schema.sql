-- PostgreSQL schema for operator-grade browser agent
-- Database backend for approvals and audit trails

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Approval requests table
CREATE TABLE IF NOT EXISTS approvals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    request_id VARCHAR(64) UNIQUE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    action_type VARCHAR(50) NOT NULL,
    selector VARCHAR(500),
    amount_usd DECIMAL(10, 2),
    risk_level VARCHAR(20),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    approved_at TIMESTAMP WITH TIME ZONE,
    approved_by VARCHAR(100),
    rejection_reason TEXT,
    INDEX idx_approvals_status (status),
    INDEX idx_approvals_created (created_at),
    INDEX idx_approvals_request_id (request_id)
);

-- Approval status history
CREATE TABLE IF NOT EXISTS approval_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    approval_id UUID NOT NULL REFERENCES approvals(id) ON DELETE CASCADE,
    old_status VARCHAR(20),
    new_status VARCHAR(20) NOT NULL,
    changed_by VARCHAR(100),
    change_reason TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    INDEX idx_history_approval (approval_id),
    INDEX idx_history_created (created_at)
);

-- Audit trail table
CREATE TABLE IF NOT EXISTS audit_trail (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id VARCHAR(100) NOT NULL,
    action_type VARCHAR(50) NOT NULL,
    action_status VARCHAR(20) NOT NULL,
    selector VARCHAR(500),
    value TEXT,
    url VARCHAR(2000),
    screenshot_path VARCHAR(500),
    error_message TEXT,
    duration_ms INTEGER,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    INDEX idx_audit_session (session_id),
    INDEX idx_audit_created (created_at),
    INDEX idx_audit_action (action_type),
    INDEX idx_audit_status (action_status)
);

-- Browser sessions table
CREATE TABLE IF NOT EXISTS browser_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id VARCHAR(100) UNIQUE NOT NULL,
    scenario_name VARCHAR(100),
    status VARCHAR(20) NOT NULL DEFAULT 'running',
    started_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    ended_at TIMESTAMP WITH TIME ZONE,
    total_actions INTEGER DEFAULT 0,
    successful_actions INTEGER DEFAULT 0,
    failed_actions INTEGER DEFAULT 0,
    artifacts_path VARCHAR(500),
    video_path VARCHAR(500),
    metadata JSONB DEFAULT '{}',
    INDEX idx_sessions_status (status),
    INDEX idx_sessions_started (started_at),
    INDEX idx_sessions_scenario (scenario_name)
);

-- Performance metrics table
CREATE TABLE IF NOT EXISTS performance_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id VARCHAR(100),
    metric_name VARCHAR(100) NOT NULL,
    metric_value DECIMAL(20, 4) NOT NULL,
    metric_unit VARCHAR(20),
    tags JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    INDEX idx_metrics_session (session_id),
    INDEX idx_metrics_name (metric_name),
    INDEX idx_metrics_created (created_at)
);

-- Policy violations table
CREATE TABLE IF NOT EXISTS policy_violations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id VARCHAR(100) NOT NULL,
    violation_type VARCHAR(50) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    url VARCHAR(2000),
    selector VARCHAR(500),
    description TEXT,
    remediation_action VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    INDEX idx_violations_session (session_id),
    INDEX idx_violations_type (violation_type),
    INDEX idx_violations_severity (severity),
    INDEX idx_violations_created (created_at)
);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Add updated_at triggers
CREATE TRIGGER update_approvals_updated_at BEFORE UPDATE ON approvals
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Views for reporting
CREATE OR REPLACE VIEW approval_summary AS
SELECT
    DATE(created_at) as date,
    status,
    COUNT(*) as count,
    AVG(EXTRACT(EPOCH FROM (approved_at - created_at))) as avg_approval_time_seconds
FROM approvals
GROUP BY DATE(created_at), status;

CREATE OR REPLACE VIEW session_summary AS
SELECT
    session_id,
    scenario_name,
    status,
    started_at,
    ended_at,
    EXTRACT(EPOCH FROM (ended_at - started_at)) as duration_seconds,
    total_actions,
    successful_actions,
    failed_actions,
    CASE WHEN total_actions > 0
         THEN ROUND(100.0 * successful_actions / total_actions, 2)
         ELSE 0 END as success_rate
FROM browser_sessions;

CREATE OR REPLACE VIEW action_performance AS
SELECT
    action_type,
    COUNT(*) as total_count,
    COUNT(CASE WHEN action_status = 'success' THEN 1 END) as success_count,
    COUNT(CASE WHEN action_status = 'failure' THEN 1 END) as failure_count,
    AVG(duration_ms) as avg_duration_ms,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY duration_ms) as p50_duration_ms,
    PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY duration_ms) as p95_duration_ms,
    PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY duration_ms) as p99_duration_ms
FROM audit_trail
WHERE duration_ms IS NOT NULL
GROUP BY action_type;

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_audit_trail_composite ON audit_trail(session_id, created_at);
CREATE INDEX IF NOT EXISTS idx_metrics_composite ON performance_metrics(metric_name, created_at);
CREATE INDEX IF NOT EXISTS idx_approvals_pending ON approvals(status) WHERE status = 'pending';

-- Grants (adjust as needed for your user)
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO operator;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO operator;
