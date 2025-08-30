# Claude.md - Operator-Grade Browser Agent Documentation

## Overview
This is an operator-grade browser agent built with Playwright (Python), LangGraph, and a human-in-the-loop approval system. The system provides safe, audited, and traced browser automation with robust guardrails.

## Architecture

### Core Components
- **Agent State Machine** (`src/operator_ops/agent/`) - LangGraph-based plan → verify → finalize flow
- **Browser Actions** (`src/operator_ops/browser/`) - Playwright session with audited actions
- **Approval System** (`src/operator_ops/approvals/`) - Human approval queue for high-risk operations
- **Policy Engine** (`src/operator_ops/policy/`) - Domain allowlist and risk thresholds
- **Instrumentation** (`src/operator_ops/instrumentation/`) - Langfuse v3 tracing integration
- **Evaluation Framework** (`src/operator_ops/evals/`) - Offline testing with quality gates

### Key Features
- **Human-in-the-Loop**: Purchase actions above $1.00 require human approval
- **Audit Trail**: Every action logged with timestamps, screenshots, and context
- **Domain Security**: Allowlist-based URL filtering with policy enforcement  
- **Observability**: Langfuse v3 integration for trace monitoring and debugging
- **Quality Gates**: Automated evaluation framework with configurable metrics

## Quick Start

### Environment Setup
```bash
# 1. Create virtual environment
python -m venv .venv && source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt
python -m playwright install

# 3. Set up environment variables (optional for tracing)
export LANGFUSE_PUBLIC_KEY="your_public_key"
export LANGFUSE_SECRET_KEY="your_secret_key" 
export LANGFUSE_HOST="https://cloud.langfuse.com"

# 4. Set Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"
```

### Available Scenarios

#### 1. Local Expense Submission (Requires Approval)
```bash
# Run expense scenario (triggers human approval for $12.34 purchase)
python -m operator_ops.cli run-scenario --name local-expense

# Approve the pending request
python -m operator_ops.cli approvals --list
python -m operator_ops.cli approvals --approve <approval-id>

# Re-run to complete the flow
python -m operator_ops.cli run-scenario --name local-expense
```

#### 2. Example Form Submission (No Approval Required)
```bash
# Run contact form scenario (harmless form submission)
python -m operator_ops.cli run-scenario --name example-form

# Single command with verification
./run_example_form.sh
```

#### 3. Portfolio Generation
```bash
# Create a portfolio package from the latest run
python -m operator_ops.cli make-portfolio

# Custom options
python -m operator_ops.cli make-portfolio --out-dir my-demo --seconds 30 --max-screens 3

# Specify a specific run directory
python -m operator_ops.cli make-portfolio --run-dir .artifacts/run-20250830-123456
```

## File Structure

```
Portfolio-Operator-grade-browser-agent/
├── src/operator_ops/
│   ├── agent/
│   │   ├── nodes.py          # LangGraph state machine nodes
│   │   └── state.py          # Agent state definition
│   ├── browser/
│   │   ├── actions.py        # Audited browser operations
│   │   └── session.py        # Playwright session management
│   ├── approvals/
│   │   └── store.py          # Human approval queue (JSONL)
│   ├── policy/
│   │   └── policy.yaml       # Domain allowlist & risk thresholds
│   ├── instrumentation/
│   │   └── tracing.py        # Langfuse v3 integration
│   ├── evals/offline/
│   │   ├── gates.yaml        # Quality gate thresholds
│   │   └── datasets/samples.yaml # Evaluation datasets
│   ├── config.py             # Global configuration
│   └── cli.py                # Command-line interface
├── static/
│   ├── expense_form.html     # Local expense demo page
│   ├── contact_form.html     # Local contact demo page
│   └── contact_success.html  # Contact success page
├── verify_audit.py           # Audit log verification script
├── run_example_form.sh       # Single command runner
└── .artifacts/               # Generated run artifacts
    └── run-YYYYMMDD-HHMMSS/
        ├── audit.jsonl       # Action audit trail
        ├── screens/          # Screenshots per action
        └── videos/           # Session recordings
```

## Key Workflows

### 1. Browser Action Flow
```
BrowserOperator.action() → 
  Policy.check() → 
  [Approval Required?] → 
  Human Approval → 
  Execute → 
  Screenshot → 
  Audit Log
```

### 2. Approval Flow
```
Action Triggers Policy → 
  Generate Approval ID → 
  Store in approvals.jsonl → 
  CLI: List/Approve → 
  Re-execute Action
```

### 3. Audit Trail & Screenshot Capture
Every action creates:
- **Timestamp**: Precise execution time
- **Action Type**: open_url, fill, click, extract_text
- **Context**: Selector, value, URL
- **Screenshot**: Visual proof of state (**automatically captured after every action**)
- **Result**: Success/failure with error details

**Critical**: Screenshots are captured after every test execution and every real browser operation - no manual intervention required.

## Configuration

### Policy Configuration (`src/operator_ops/policy/policy.yaml`)
```yaml
domains:
  allowlist:
    - "file://"                    # Local demo pages
    - "https://example.com"        
    - "https://demo.playwright.dev"
risk:
  purchase_threshold_usd: 1.00     # Approval threshold
  sensitive_keywords:              # PII detection
    - "ssn"
    - "social security"
    - "credit card"
    - "password"
```

### Environment Variables
```bash
# Model Configuration
PRIMARY_MODEL="openai/gpt-4o-mini"      # Default model
REASONER_MODEL="openai/o3-mini"         # Reasoning model

# Langfuse Tracing (Optional)
LANGFUSE_PUBLIC_KEY=""                  # Your Langfuse public key
LANGFUSE_SECRET_KEY=""                  # Your Langfuse secret key  
LANGFUSE_HOST="https://cloud.langfuse.com"
```

## Testing & Verification

### Manual Testing
```bash
# Test both scenarios (screenshots automatically captured after every action)
python -m operator_ops.cli run-scenario --name local-expense
python -m operator_ops.cli run-scenario --name example-form

# Verify audit logs
python verify_audit.py .artifacts/run-YYYYMMDD-HHMMSS

# Create portfolio package after testing
python -m operator_ops.cli make-portfolio
```

### Automated Verification
The `verify_audit.py` script validates:
1. **Form Access**: Contact form was opened successfully
2. **Data Entry**: All required fields (name, email, message) filled
3. **Submission**: Submit clicked and success message extracted

```bash
# Run with automatic verification (screenshots captured throughout)
./run_example_form.sh

# Generate portfolio after verification
python -m operator_ops.cli make-portfolio
```

### Quality Gates (`src/operator_ops/evals/offline/gates.yaml`)
```yaml
quality:
  groundedness: 0.80      # Factual accuracy
  answer_relevance: 0.85  # Response relevance
  tool_precision: 0.90    # Tool usage accuracy
  tool_recall: 0.80       # Tool coverage
performance:
  latency_p95_ms: 7000    # 95th percentile latency
  cost_per_task_usd: 0.02 # Cost efficiency
reliability:
  tool_error_rate: 0.05   # Error rate threshold
```

## Debugging & Monitoring

### Local Debugging
1. **Screenshots**: Check `.artifacts/run-*/screens/` for visual state (**automatically captured after every browser action**)
2. **Videos**: Review `.artifacts/run-*/videos/` for full sessions  
3. **Audit Logs**: Examine `.artifacts/run-*/audit.jsonl` for actions
4. **Approvals**: Check `src/.artifacts/approvals.jsonl` for pending/completed
5. **Portfolio**: Use `python -m operator_ops.cli make-portfolio` to create a curated demo package

### Langfuse Tracing
When configured, view traces at your Langfuse dashboard:
- **Plan Events**: Agent planning steps
- **Action Events**: Browser operations  
- **Approval Events**: Human-in-the-loop flows
- **Error Events**: Failure analysis

### Common Issues
1. **Approval Stuck**: Check `approvals.jsonl` formatting, use CLI to approve
2. **Policy Violations**: Verify domain allowlist in `policy.yaml`
3. **Screenshots Missing**: Ensure sufficient disk space in `.artifacts/`
4. **Tracing Silent**: Verify Langfuse environment variables

## Extension Points

### Adding New Scenarios
1. Create HTML form in `static/`
2. Add scenario branch in `cli.py`:
   ```python
   elif name == "new-scenario":
       form_url = (base / "new_form.html").as_uri()
       receipt_selector = "h2.success"
       scenario_type = "new_type"
   ```
3. Add action logic for scenario type
4. Update `verify_audit.py` for new assertions

### Custom Risk Policies
1. Modify `policy.yaml` thresholds
2. Extend `browser/actions.py` risk detection
3. Add new approval triggers in `needs_approval()`

### Advanced Tracing  
1. Add custom events in `tracing.py`
2. Instrument new components with `trace(event, data)`
3. Create dashboard views for specific workflows

## Security Considerations

- **Domain Filtering**: Only allowlisted domains accessible
- **Action Auditing**: Complete trail with visual proof
- **Approval Gates**: Human oversight for sensitive operations
- **Credential Safety**: No secrets logged or exposed
- **Sandboxing**: Playwright containment with headless mode

## Portfolio Generation

The `make-portfolio` command creates a professional demo package:

```bash
# Generate portfolio from latest run
python -m operator_ops.cli make-portfolio
```

**Creates `portfolio/` directory with:**
- **Best Screenshots**: 5 smartly selected screenshots (prioritizes approval_needed, open_url, extract_text, fill, click)
- **Demo Video**: Trimmed to 60s MP4 using ffmpeg (or full copy if ffmpeg unavailable)
- **Audit Sample**: 5 key audit log entries showing critical actions
- **System Card**: Documentation copied from root directory
- **Interview Script**: 90-second talking points with metrics integration

**Command Options:**
- `--run-dir PATH`: Specify custom run directory (defaults to latest)
- `--out-dir DIR`: Custom output folder (defaults to "portfolio")
- `--seconds N`: Target video length (defaults to 60)
- `--max-screens N`: Screenshot count (defaults to 5)

**Portfolio Contents:**
```
portfolio/
├── screens/               # Best 5 screenshots
├── demo.mp4              # Trimmed session video
├── audit_sample.jsonl    # Key audit events
├── System_Card.md        # Project documentation
└── interview_script.txt  # 90-second demo script
```

## Production Readiness

This system demonstrates:
- ✅ **Audit Compliance**: Complete action trail with screenshots after every operation
- ✅ **Human Oversight**: Configurable approval workflows
- ✅ **Security Controls**: Domain allowlisting and risk assessment
- ✅ **Observability**: Distributed tracing with Langfuse
- ✅ **Quality Assurance**: Automated testing with gates
- ✅ **Error Handling**: Graceful failure with context preservation
- ✅ **Portfolio Generation**: Professional demo packages with curated artifacts

For production deployment, consider:
- Database backend for approvals/audit (vs. JSONL files)
- Authentication/authorization for approval interface
- Multi-tenant isolation and resource management
- SLA monitoring and alerting integration
- Backup/archival policies for audit data

---

**Generated with** 🤖 **Claude Code** - Enhanced with Langfuse v3 tracing integration, comprehensive audit verification, and production-ready automation workflows.