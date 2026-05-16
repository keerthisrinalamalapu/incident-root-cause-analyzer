# Testing Guide - AI-Powered Incident Root Cause Analyzer

This guide will help you test whether the project is working correctly.

## 🔍 Quick Status Check

Run this command to check if everything is set up correctly:

```bash
cd backend/python-agent-service
python test_setup.py
```

This will validate:
- ✅ All required files exist
- ✅ Python packages are installed
- ✅ Environment variables are configured
- ✅ Modules can be imported

---

## 📋 Prerequisites Checklist

### Required Software
- [ ] Python 3.10 or higher installed
- [ ] Java 17 or higher installed
- [ ] Maven 3.8+ installed
- [ ] Git installed

### API Keys
- [ ] OpenAI API Key OR Azure OpenAI credentials
- [ ] (Optional) LangSmith API Key for tracing

---

## 🚀 Step-by-Step Testing

### Step 1: Verify Python Environment

```bash
# Check Python version (should be 3.10+)
python --version

# Navigate to Python service
cd backend/python-agent-service

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

**Expected Output:** All packages install successfully without errors.

---

### Step 2: Configure Environment

```bash
# Copy example environment file
copy .env.example .env    # Windows
# OR
cp .env.example .env      # Linux/Mac

# Edit .env file and add your API key
# Required: OPENAI_API_KEY=sk-your-key-here
```

**Verify:** Open `.env` file and ensure `OPENAI_API_KEY` is set.

---

### Step 3: Run Setup Validation

```bash
python test_setup.py
```

**Expected Output:**
```
╔==========================================================╗
║          AI-Powered Incident Root Cause Analyzer        ║
║                  Setup Validation Test                  ║
╚==========================================================╝

Testing File Structure
============================================================
✅ main.py
✅ requirements.txt
✅ config/settings.py
... (all files should show ✅)

Testing Package Imports
============================================================
✅ FastAPI                - OK
✅ Uvicorn                - OK
✅ LangChain              - OK
... (all packages should show ✅)

Testing Environment Configuration
============================================================
✅ .env file exists
✅ OpenAI API Key configured

Testing Custom Module Imports
============================================================
✅ Settings               - OK
✅ API Routes             - OK
... (all modules should show ✅)

Test Summary
============================================================
File Structure            ✅ PASS
Package Imports           ✅ PASS
Environment Config        ✅ PASS
Module Imports            ✅ PASS

🎉 All tests passed! The service is ready to run.
```

---

### Step 4: Start Python Agent Service

```bash
# Make sure you're in backend/python-agent-service directory
# and virtual environment is activated

python main.py
```

**Expected Output:**
```
INFO: Starting AI-Powered Incident Root Cause Analyzer Agent Service
INFO: Vector store initialized successfully
INFO: Application startup complete
INFO: Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

**Verify:** Service is running without errors.

---

### Step 5: Test API Endpoints

Open a new terminal and test the health endpoint:

```bash
# Test health check
curl http://localhost:8000/api/health/status

# Expected response:
# {
#   "status": "healthy",
#   "service": "incident-root-cause-analyzer-agent-service",
#   "version": "1.0.0"
# }
```

**Access API Documentation:**
- Open browser: http://localhost:8000/docs
- You should see the FastAPI Swagger UI with all endpoints

---

### Step 6: Test Incident Analysis

```bash
# Test incident analysis endpoint
curl -X POST http://localhost:8000/api/incidents/analyze \
  -H "Content-Type: application/json" \
  -d "{
    \"incident_id\": \"TEST-001\",
    \"time_range\": {
      \"start\": \"2024-01-15T10:30:00Z\",
      \"end\": \"2024-01-15T10:35:00Z\"
    },
    \"services\": [\"api-service\", \"database-service\"],
    \"severity\": \"HIGH\",
    \"description\": \"Database connection pool exhaustion\",
    \"enable_human_in_loop\": false
  }"
```

**Expected Response:** JSON with analysis results including:
- `log_analysis`: Log analysis results
- `metric_correlation`: Metric correlation results
- `anomaly_detection`: Anomaly detection results
- `summary`: Incident summary with recommendations

---

### Step 7: Test Spring Boot Services (Optional)

```bash
# Navigate to Spring Boot services
cd ../../spring-boot-services

# Build all services
mvn clean install

# Run incident service
cd incident-service
mvn spring-boot:run
```

**Expected Output:**
```
Started IncidentServiceApplication in X.XXX seconds
Tomcat started on port(s): 8080 (http)
```

**Test Spring Boot endpoint:**
```bash
curl http://localhost:8080/actuator/health
```

---

## 🐛 Troubleshooting

### Issue: Import errors when running test_setup.py

**Solution:**
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# If specific package fails, install individually:
pip install langchain==0.1.0
pip install langgraph==0.0.20
```

---

### Issue: "OPENAI_API_KEY not found"

**Solution:**
1. Verify `.env` file exists in `backend/python-agent-service/`
2. Open `.env` and add: `OPENAI_API_KEY=sk-your-actual-key`
3. Restart the Python service

---

### Issue: "Port 8000 already in use"

**Solution:**
```bash
# Windows: Find and kill process
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac: Kill process
lsof -ti:8000 | xargs kill -9

# Or change port in .env:
API_PORT=8001
```

---

### Issue: ChromaDB initialization fails

**Solution:**
```bash
# Delete and recreate vector store
rm -rf data/chroma    # Linux/Mac
rmdir /s data\chroma  # Windows

# Restart Python service (will recreate automatically)
```

---

### Issue: Module import errors

**Solution:**
```bash
# Ensure all __init__.py files exist
ls -la agents/__init__.py
ls -la tools/__init__.py
ls -la config/__init__.py
ls -la api/__init__.py
ls -la workflows/__init__.py
ls -la rag/__init__.py

# If missing, they should have been created by the setup
```

---

## ✅ Success Criteria

Your system is working correctly if:

1. ✅ `python test_setup.py` shows all tests passing
2. ✅ Python service starts without errors
3. ✅ Health check endpoint returns 200 OK
4. ✅ API documentation is accessible at http://localhost:8000/docs
5. ✅ Test incident analysis completes successfully
6. ✅ (Optional) Spring Boot service starts and responds

---

## 📊 Expected Test Results

### Successful Incident Analysis Response

```json
{
  "incident_id": "TEST-001",
  "status": "completed",
  "log_analysis": {
    "agent": "log_analyzer",
    "summary": "Analysis of logs identified database connection errors...",
    "errors_found": [...],
    "confidence": 0.85
  },
  "metric_correlation": {
    "agent": "metric_correlator",
    "summary": "Metrics show connection pool exhaustion...",
    "metric_anomalies": [...],
    "confidence": 0.80
  },
  "anomaly_detection": {
    "agent": "anomaly_detector",
    "summary": "Root cause identified as connection pool exhaustion...",
    "root_cause_hypothesis": "Database connection pool exhaustion...",
    "confidence": 0.85,
    "severity": "HIGH"
  },
  "summary": {
    "agent": "summary_writer",
    "summary": "Comprehensive incident report...",
    "recommendations": [
      "Increase database connection pool size",
      "Implement connection leak detection",
      ...
    ]
  },
  "requires_approval": false,
  "current_step": "summary_writer"
}
```

---

## 🎯 Next Steps After Successful Testing

1. **Explore API Documentation**
   - Visit http://localhost:8000/docs
   - Try different endpoints using the interactive UI

2. **Test Different Scenarios**
   - Memory leak detection
   - Network latency issues
   - CPU spike analysis

3. **Enable Human-in-the-Loop**
   - Set `enable_human_in_loop: true` in requests
   - Test approval workflow

4. **Monitor with LangSmith** (Optional)
   - Add `LANGCHAIN_API_KEY` to `.env`
   - Set `LANGCHAIN_TRACING_V2=true`
   - View traces at https://smith.langchain.com/

5. **Integrate with Spring Boot**
   - Start Spring Boot incident service
   - Test end-to-end flow through Java API

---

## 📞 Support

If you encounter issues not covered in this guide:

1. Check the logs in `backend/python-agent-service/logs/`
2. Review error messages carefully
3. Ensure all prerequisites are met
4. Verify API keys are valid and have sufficient credits

---

## 🎉 Congratulations!

If all tests pass, your AI-Powered Incident Root Cause Analyzer is fully functional and ready to analyze incidents!

**Key Features Working:**
- ✅ Multi-agent orchestration with LangGraph
- ✅ RAG-powered context retrieval
- ✅ Log and metric analysis
- ✅ Anomaly detection
- ✅ Automated incident summarization
- ✅ Human-in-the-loop approval workflow