#!/usr/bin/env python3
"""
Test script to verify Langfuse v3 tracing connection and demonstrate enhanced instrumentation
"""
import sys
import os
sys.path.insert(0, 'src')

def test_connection():
    """Test basic Langfuse connection"""
    from operator_ops.instrumentation.tracing import get_tracer
    
    tracer = get_tracer()
    if not tracer:
        print("❌ Langfuse not configured - set LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY")
        return False
        
    try:
        import time
        # Send a simple test trace (correct v3 API)
        trace = tracer.trace(
            name="langfuse_connection_test",
            input={"test": "connection", "timestamp": time.time()}
        )
        
        # Send test event  
        event = tracer.event(
            name="connection_test_event",
            input={"message": "Testing Langfuse v3 connection"},
            metadata={"timestamp": time.time()}
        )
        
        print("✅ Langfuse connection test successful - traces should appear in your dashboard")
        return True
    except Exception as e:
        print(f"❌ Langfuse connection test failed: {e}")
        return False

def test_enhanced_tracing():
    """Test enhanced LangGraph node tracing"""
    from operator_ops.instrumentation.tracing import get_tracer
    import time
    
    tracer = get_tracer()
    if not tracer:
        print("❌ Using fallback logging (Langfuse not configured)")
        return False
        
    # Simulate enhanced node tracing
    try:
        # Create a trace for the entire agent flow
        agent_trace = tracer.trace(
            name="operator_browser_agent_flow",
            input={
                "scenario": "local-expense", 
                "query": "Fill expense form and submit for approval"
            },
            metadata={"project": "operator-browser-agent", "version": "v1.0"}
        )
        
        # Simulate planner node
        planner_span = tracer.span(
            name="langgraph_node_planner",
            input={"query": "Fill expense form", "step": "planning"},
            metadata={"node_type": "planner", "framework": "langgraph"}
        )
        time.sleep(0.1)  # Simulate work
        planner_span.end(
            output={"plan": "1) open form; 2) fill data; 3) submit with approval"},
            metadata={"execution_time_ms": 100, "status": "success"}
        )
        
        # Simulate verify node
        verify_span = tracer.span(
            name="langgraph_node_verify",
            input={"plan": "verification step", "audit_logs": "checking..."},
            metadata={"node_type": "verify", "framework": "langgraph"}
        )
        time.sleep(0.05)  # Simulate work
        verify_span.end(
            output={"metrics": {"groundedness": 0.92, "success": True}},
            metadata={"execution_time_ms": 50, "status": "success"}
        )
        
        # Simulate finalize node
        finalize_span = tracer.span(
            name="langgraph_node_finalize",
            input={"verified": True, "artifacts_ready": True},
            metadata={"node_type": "finalize", "framework": "langgraph"}
        )
        time.sleep(0.02)  # Simulate work
        finalize_span.end(
            output={"final": "Process completed with approval", "artifacts": ".artifacts/run-*"},
            metadata={"execution_time_ms": 20, "status": "success"}
        )
        
        # Complete the agent trace
        agent_trace.update(
            output={"status": "completed", "approval_required": True, "artifacts_generated": True}
        )
        
        print("✅ Enhanced tracing test successful - check your Langfuse dashboard")
        print("   Look for: 'operator_browser_agent_flow' and 'langgraph_node_*' traces")
        return True
        
    except Exception as e:
        print(f"❌ Enhanced tracing test failed: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Testing Langfuse v3 Connection...")
    print(f"LANGFUSE_PUBLIC_KEY: {'✅ Set' if os.getenv('LANGFUSE_PUBLIC_KEY') else '❌ Not set'}")
    print(f"LANGFUSE_SECRET_KEY: {'✅ Set' if os.getenv('LANGFUSE_SECRET_KEY') else '❌ Not set'}")
    print(f"LANGFUSE_HOST: {os.getenv('LANGFUSE_HOST', 'https://cloud.langfuse.com')}")
    print()
    
    # Test basic connection
    if test_connection():
        print("\n🚀 Testing Enhanced Tracing...")
        test_enhanced_tracing()
    else:
        print("\n⚠️  Set your Langfuse credentials to test enhanced tracing:")
        print("export LANGFUSE_PUBLIC_KEY=pk_lf_...")
        print("export LANGFUSE_SECRET_KEY=sk_lf_...")