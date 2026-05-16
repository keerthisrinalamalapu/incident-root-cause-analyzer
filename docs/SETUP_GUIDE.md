# Setup and Deployment Guide

## AI-Powered Incident Root Cause Analyzer

This guide will help you set up and run the complete system including both Java Spring Boot services and Python agent orchestration layer.

---

## 📋 Prerequisites

### Required Software
- **Java 17+** - For Spring Boot microservices
- **Maven 3.8+** - For building Java projects
- **Python 3.10+** - For LangChain/LangGraph agents
- **Node.js 18+** (Optional) - For frontend
- **Git** - For version control

### API Keys Required
- **OpenAI API Key** OR **Azure OpenAI credentials**
- **LangSmith API Key** (Optional - for agent evaluation)

---

## 🚀 Quick Start

### Step 1: Clone and Navigate to Project

```bash
cd incident-root-cause-analyzer
```

### Step 2: Set Up Python Agent Service

```bash
# Navigate to Python service
cd backend/python-agent-service

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file from example
copy .env.example .env  # Windows
# OR
cp .env.example .env    # Linux/Mac

# Edit .env and add your API keys
# Required: OPENAI_API_KEY or Azure OpenAI credentials
```

### Step 3: Set Up Spring Boot Services

```bash
# Navigate to Spring Boot services
cd ../../backend/spring-boot-services

# Build all services
mvn clean install

# This will build:
# - common module
# - incident-service
# - gateway-service (if implemented)
# - Other microservices
```

---

## 🔧 Configuration

### Python Agent Service Configuration

Edit `backend/python-agent-service/.env`:

```env
# OpenAI Configuration (Option 1)
OPENAI_API_KEY=sk-your-openai-api-key-here
OPENAI_MODEL=gpt-4-turbo-preview

# Azure OpenAI Configuration (Option 2)
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-azure-key
AZURE_OPENAI_DEPLOYMENT=gpt-4
AZURE_OPENAI_API_VERSION=2024-02-15-preview

# LangSmith (Optional - for evaluation)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your-langsmith-key
LANGCHAIN_PROJECT=incident-root-cause-analyzer

# Vector Store
CHROMA_PERSIST_DIRECTORY=./data/chroma
EMBEDDING_MODEL=text-embedding-ada-002

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Agent Configuration
MAX_ITERATIONS=10
AGENT_TIMEOUT=300
ENABLE_HUMAN_IN_LOOP=true
```

### Spring Boot Configuration

Edit `backend/spring-boot-services/incident-service/src/main/resources/application.yml`:

```yaml
python:
  agent:
    service:
      url: http://localhost:8000  # Python agent service URL
```

---

## 🏃 Running the Application

### Terminal 1: Start Python Agent Service

```bash
cd backend/python-agent-service
source venv/bin/activate  # or venv\Scripts\activate on Windows
python main.py
```

Expected output:
```
INFO: Starting AI-Powered Incident Root Cause Analyzer Agent Service
INFO: Vector store initialized successfully
INFO: Application startup complete
INFO: Uvicorn running on http://0.0.0.0:8000
```

### Terminal 2: Start Spring Boot Incident Service

```bash
cd backend/spring-boot-services/incident-service
mvn spring-boot:run
```

Expected output:
```
Started IncidentServiceApplication in X.XXX seconds
Tomcat started on port(s): 8080 (http)
```

---

## 🧪 Testing the System

### 1. Health Check

```bash
# Python Agent Service
curl http://localhost:8000/api/health/status

# Spring Boot Service
curl http://localhost:8080/actuator/health
```

### 2. Analyze an Incident

```bash
curl -X POST http://localhost:8080/api/incidents/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "incidentId": "INC-001",
    "timeRange": {
      "start": "2024-01-15T10:30:00Z",
      "end": "2024-01-15T10:35:00Z"
    },
    "services": ["api-service", "database-service"],
    "severity": "HIGH",
    "description": "Database connection pool exhaustion",
    "enableHumanInLoop": false
  }'
```

### 3. Access API Documentation

- **Swagger UI (Spring Boot)**: http://localhost:8080/swagger-ui.html
- **FastAPI Docs (Python)**: http://localhost:8000/docs
- **ReDoc (Python)**: http://localhost:8000/redoc

---

## 📊 Sample Test Scenarios

### Scenario 1: Database Connection Pool Exhaustion

```json
{
  "incidentId": "INC-DB-001",
  "timeRange": {
    "start": "2024-01-15T10:30:00Z",
    "end": "2024-01-15T10:35:00Z"
  },
  "services": ["api-service", "database-service"],
  "severity": "HIGH",
  "description": "Multiple database connection timeout errors"
}
```

### Scenario 2: Memory Leak Detection

```json
{
  "incidentId": "INC-MEM-001",
  "timeRange": {
    "start": "2024-01-15T08:00:00Z",
    "end": "2024-01-15T12:00:00Z"
  },
  "services": ["api-service"],
  "severity": "CRITICAL",
  "description": "Gradual memory increase leading to OOM"
}
```

### Scenario 3: Network Latency Spike

```json
{
  "incidentId": "INC-NET-001",
  "timeRange": {
    "start": "2024-01-15T14:00:00Z",
    "end": "2024-01-15T14:30:00Z"
  },
  "services": ["api-service", "payment-service"],
  "severity": "MEDIUM",
  "description": "Increased response times and timeouts"
}
```

---

## 🔍 Monitoring and Debugging

### View Logs

**Python Service:**
```bash
tail -f backend/python-agent-service/logs/agent-service.log
```

**Spring Boot Service:**
```bash
# Logs are printed to console by default
# Check application.yml for log configuration
```

### Access H2 Database Console

URL: http://localhost:8080/h2-console

- JDBC URL: `jdbc:h2:mem:incidentdb`
- Username: `sa`
- Password: (leave empty)

### LangSmith Tracing (if enabled)

Visit: https://smith.langchain.com/

View agent execution traces, tool calls, and performance metrics.

---

## 🎯 Key Features to Demo

### 1. Multi-Agent Orchestration
- Log Analyzer Agent
- Metric Correlator Agent
- Anomaly Detector Agent
- Summary Writer Agent

### 2. RAG-Powered Analysis
- Vector store with runbooks
- Context-aware recommendations
- Historical incident patterns

### 3. Human-in-the-Loop
- Approval checkpoints for low-confidence analyses
- Manual review and approval workflow

### 4. Streaming Responses
- Real-time analysis updates
- Progressive result delivery

### 5. Tool Integration
- Log search tool
- Metric query tool
- Alert lookup tool

---

## 🐛 Troubleshooting

### Python Service Won't Start

**Issue**: Import errors or missing dependencies
```bash
# Solution: Reinstall dependencies
pip install --upgrade -r requirements.txt
```

**Issue**: OpenAI API key not found
```bash
# Solution: Check .env file exists and contains valid API key
cat .env | grep OPENAI_API_KEY
```

### Spring Boot Service Won't Start

**Issue**: Port 8080 already in use
```bash
# Solution: Change port in application.yml or kill process
# Windows:
netstat -ano | findstr :8080
taskkill /PID <PID> /F

# Linux/Mac:
lsof -ti:8080 | xargs kill -9
```

**Issue**: Cannot connect to Python service
```bash
# Solution: Verify Python service is running
curl http://localhost:8000/
```

### Vector Store Issues

**Issue**: ChromaDB initialization fails
```bash
# Solution: Delete and recreate vector store
rm -rf backend/python-agent-service/data/chroma
# Restart Python service to reinitialize
```

---

## 📦 Building for Production

### Python Service

```bash
# Create production requirements
pip freeze > requirements-prod.txt

# Build Docker image (if Dockerfile provided)
docker build -t incident-analyzer-agent:latest .
```

### Spring Boot Services

```bash
# Build executable JAR
cd backend/spring-boot-services/incident-service
mvn clean package -DskipTests

# Run JAR
java -jar target/incident-service-1.0.0.jar
```

---

## 🔐 Security Considerations

1. **API Keys**: Never commit `.env` files to version control
2. **CORS**: Configure appropriate CORS policies for production
3. **Authentication**: Implement OAuth2/JWT for API endpoints
4. **Rate Limiting**: Add rate limiting to prevent abuse
5. **Input Validation**: All inputs are validated using Pydantic/Jakarta Validation

---

## 📚 Additional Resources

- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Spring Boot Documentation](https://spring.io/projects/spring-boot)
- [Spring AI Documentation](https://docs.spring.io/spring-ai/reference/)
- [ChromaDB Documentation](https://docs.trychroma.com/)

---

## 🤝 Support

For issues or questions:
1. Check the troubleshooting section
2. Review application logs
3. Consult API documentation
4. Check sample data format

---

## ✅ Verification Checklist

- [ ] Python 3.10+ installed
- [ ] Java 17+ installed
- [ ] Maven 3.8+ installed
- [ ] OpenAI/Azure OpenAI API key configured
- [ ] Python dependencies installed
- [ ] Spring Boot services built successfully
- [ ] Python agent service starts without errors
- [ ] Spring Boot service starts without errors
- [ ] Health checks pass
- [ ] Sample incident analysis works
- [ ] Swagger UI accessible
- [ ] FastAPI docs accessible

---

**Ready to analyze incidents with AI! 🚀**