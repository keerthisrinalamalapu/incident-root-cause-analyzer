"""
Test Setup Script
Validates the Python agent service setup and dependencies
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test if all required packages can be imported"""
    print("=" * 60)
    print("Testing Python Package Imports")
    print("=" * 60)
    
    packages = [
        ("fastapi", "FastAPI"),
        ("uvicorn", "Uvicorn"),
        ("pydantic", "Pydantic"),
        ("dotenv", "python-dotenv"),
        ("loguru", "Loguru"),
        ("langchain", "LangChain"),
        ("langchain_openai", "LangChain OpenAI"),
        ("langchain_community", "LangChain Community"),
        ("langgraph", "LangGraph"),
        ("chromadb", "ChromaDB"),
        ("openai", "OpenAI"),
    ]
    
    results = []
    for package, name in packages:
        try:
            __import__(package)
            print(f"[OK] {name:25} - OK")
            results.append(True)
        except ImportError as e:
            print(f"[FAIL] {name:25} - MISSING ({e})")
            results.append(False)
    
    print()
    return all(results)


def test_environment():
    """Test environment configuration"""
    print("=" * 60)
    print("Testing Environment Configuration")
    print("=" * 60)
    
    env_file = Path(".env")
    if env_file.exists():
        print(f"[OK] .env file exists")
        
        # Check for required variables
        from dotenv import load_dotenv
        load_dotenv()
        
        required_vars = ["OPENAI_API_KEY"]
        optional_vars = ["AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY"]
        
        has_openai = os.getenv("OPENAI_API_KEY")
        has_azure = os.getenv("AZURE_OPENAI_ENDPOINT") and os.getenv("AZURE_OPENAI_API_KEY")
        
        if has_openai or has_azure:
            if has_openai:
                print(f"[OK] OpenAI API Key configured")
            if has_azure:
                print(f"[OK] Azure OpenAI configured")
            print()
            return True
        else:
            print(f"[FAIL] No LLM provider configured (need OpenAI or Azure OpenAI)")
            print()
            return False
    else:
        print(f"[FAIL] .env file not found")
        print(f"   Create .env from .env.example and add your API keys")
        print()
        return False


def test_file_structure():
    """Test if all required files exist"""
    print("=" * 60)
    print("Testing File Structure")
    print("=" * 60)
    
    required_files = [
        "main.py",
        "requirements.txt",
        ".env.example",
        "config/settings.py",
        "config/__init__.py",
        "api/routes.py",
        "api/__init__.py",
        "agents/log_analyzer_agent.py",
        "agents/metric_correlator_agent.py",
        "agents/anomaly_detector_agent.py",
        "agents/summary_writer_agent.py",
        "agents/__init__.py",
        "tools/log_search_tool.py",
        "tools/metric_query_tool.py",
        "tools/__init__.py",
        "workflows/incident_analysis_graph.py",
        "workflows/__init__.py",
        "rag/vector_store.py",
        "rag/__init__.py",
    ]
    
    results = []
    for file_path in required_files:
        path = Path(file_path)
        if path.exists():
            print(f"[OK] {file_path}")
            results.append(True)
        else:
            print(f"[FAIL] {file_path} - MISSING")
            results.append(False)
    
    print()
    return all(results)


def test_module_imports():
    """Test if custom modules can be imported"""
    print("=" * 60)
    print("Testing Custom Module Imports")
    print("=" * 60)
    
    modules = [
        ("config.settings", "Settings"),
        ("api.routes", "API Routes"),
        ("agents.log_analyzer_agent", "Log Analyzer Agent"),
        ("agents.metric_correlator_agent", "Metric Correlator Agent"),
        ("agents.anomaly_detector_agent", "Anomaly Detector Agent"),
        ("agents.summary_writer_agent", "Summary Writer Agent"),
        ("tools.log_search_tool", "Log Search Tool"),
        ("tools.metric_query_tool", "Metric Query Tool"),
        ("workflows.incident_analysis_graph", "Incident Analysis Workflow"),
        ("rag.vector_store", "Vector Store Manager"),
    ]
    
    results = []
    for module, name in modules:
        try:
            __import__(module)
            print(f"[OK] {name:30} - OK")
            results.append(True)
        except Exception as e:
            print(f"[FAIL] {name:30} - ERROR: {str(e)[:50]}")
            results.append(False)
    
    print()
    return all(results)


def main():
    """Run all tests"""
    print("\n")
    print("=" * 60)
    print("  AI-Powered Incident Root Cause Analyzer")
    print("         Setup Validation Test")
    print("=" * 60)
    print()
    
    # Change to script directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # Run tests
    test_results = {
        "File Structure": test_file_structure(),
        "Package Imports": test_imports(),
        "Environment Config": test_environment(),
        "Module Imports": test_module_imports(),
    }
    
    # Summary
    print("=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    for test_name, result in test_results.items():
        status = "[PASS]" if result else "[FAIL]"
        print(f"{test_name:25} {status}")
    
    print()
    
    all_passed = all(test_results.values())
    
    if all_passed:
        print("SUCCESS! All tests passed! The service is ready to run.")
        print()
        print("Next steps:")
        print("1. Ensure .env file has valid API keys")
        print("2. Run: python main.py")
        print("3. Access API docs at: http://localhost:8000/docs")
        return 0
    else:
        print("WARNING: Some tests failed. Please fix the issues above.")
        print()
        print("Common fixes:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Create .env file: copy .env.example .env")
        print("3. Add your OpenAI API key to .env")
        return 1


if __name__ == "__main__":
    sys.exit(main())

 
