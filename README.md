# AI-Powered Incident Root Cause Analyzer

An intelligent platform that helps engineering and operations teams rapidly identify, analyze, and summarize production incidents using agentic AI workflows powered by LangChain, LangGraph, and modern GenAI orchestration frameworks.

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend Layer                           │
│                    (React/Simple Web UI)                         │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ REST API
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                   Spring Boot Microservices                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   Gateway    │  │   Incident   │  │    Alert     │         │
│  │   Service    │  │   Service    │  │   Service    │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │     Log      │  │   Metrics    │  │  Spring AI   │         │
│  │   Service    │  │   Service    │  │  Integration │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ REST/gRPC
                             │
┌────────────────────────────▼────────────────────────────────────┐
│              Python Agent Orchestration Layer                    │
│                    (LangChain + LangGraph)                       │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              LangGraph Multi-Agent Workflow               │  │
│  │                                                            │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │  │
│  │  │     Log     │  │   Metric    │  │   Anomaly   │      │  │
│  │  │   Analyzer  │→ │ Correlator  │→ │  Detector   │      │  │
│  │  │    Agent    │  │    Agent    │  │    Agent    │      │  │
│  │  └─────────────┘  └─────────────┘  └─────────────┘      │  │
│  │         │                │                 │              │  │
│  │         └────────────────┼─────────────────┘              │  │
│  │                          ▼                                │  │
│  │                  ┌─────────────┐                          │  │
│  │                  │   Summary   │                          │  │
│  │                  │   Writer    │                          │  │
│  │                  │    Agent    │                          │  │
│  │                  └─────────────┘                          │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    RAG Components                         │  │
│  │  • Vector Store (ChromaDB)                                │  │
│  │  • Embeddings (OpenAI/Azure)                              │  │
│  │  • Document Loaders                                       │  │
│  │  • Retrievers                                             │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                   LangChain Tools                         │  │
│  │  • Log Search Tool                                        │  │
│  │  • Metric Query Tool                                      │  │
│  │  • Alert Lookup Tool                                      │  │
│  │  • Knowledge Base Tool                                    │  │
│  └──────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

## 🚀 Features

### Core Features
- **Multi-Agent Orchestration**: LangGraph-based workflow with specialized agents
- **RAG-Powered Analysis**: Context-aware root cause analysis using vector stores
- **Log Correlation**: Intelligent parsing and correlation of distributed system logs
- **Anomaly Detection**: AI-powered detection of unusual patterns in metrics
- **Incident Summarization**: Human-readable summaries with recommended actions
- **Tool Integration**: Custom LangChain tools for data source interaction

### Bonus Features
- **Spring AI Integration**: Native Java/Spring Boot LLM orchestration
- **Human-in-the-Loop**: Analyst approval checkpoints in LangGraph
- **Multi-Agent Collaboration**: Defined handoffs between specialized agents
- **Streaming Responses**: Real-time incident analysis updates
- **Evaluation Harness**: Agent accuracy measurement

## 📋 Technology Stack

### Backend Services (Java)
- **Framework**: Spring Boot 3.2+
- **Architecture**: Microservices
- **API**: REST with OpenAPI/Swagger
- **Spring AI**: LLM integration and orchestration

### Agent Orchestration (Python)
- **LangGraph**: Stateful multi-agent workflows
- **LangChain**: Chains, retrievers, tools, output parsers
- **Vector Store**: ChromaDB
- **LLM Provider**: OpenAI/Azure OpenAI/Gemini

### Data Layer
- **Vector Database**: ChromaDB
- **Embeddings**: OpenAI text-embedding-ada-002
- **Storage**: File-based for demo (PostgreSQL for production)

## 📁 Project Structure

```
incident-root-cause-analyzer/
├── backend/
│   ├── spring-boot-services/
│   │   ├── gateway-service/
│   │   ├── incident-service/
│   │   ├── log-service/
│   │   ├── alert-service/
│   │   ├── metrics-service/
│   │   └── spring-ai-service/
│   └── python-agent-service/
│       ├── agents/
│       ├── tools/
│       ├── rag/
│       ├── workflows/
│       └── api/
├── frontend/
│   └── simple-ui/
├── sample-data/
│   ├── logs/
│   ├── metrics/
│   └── alerts/
└── docs/
    ├── architecture.md
    ├── api-documentation.md
    └── demo-guide.md
```

## 🛠️ Setup Instructions

### Prerequisites
- Java 17+
- Python 3.10+
- Maven 3.8+
- Node.js 18+ (for frontend)
- OpenAI API Key or Azure OpenAI credentials

### Backend Setup (Spring Boot)

```bash
cd backend/spring-boot-services
mvn clean install
```

### Python Agent Service Setup

```bash
cd backend/python-agent-service
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Environment Variables

Create `.env` file:
```
OPENAI_API_KEY=your_api_key_here
AZURE_OPENAI_ENDPOINT=your_endpoint
AZURE_OPENAI_API_KEY=your_key
LANGCHAIN_API_KEY=your_langsmith_key
```

## 🚀 Running the Application

### Start Spring Boot Services
```bash
cd backend/spring-boot-services
mvn spring-boot:run
```

### Start Python Agent Service
```bash
cd backend/python-agent-service
python main.py
```

### Access the Application
- API Gateway: http://localhost:8080
- Swagger UI: http://localhost:8080/swagger-ui.html
- Python Agent API: http://localhost:8000
- Frontend: http://localhost:3000

## 📊 Sample Data

The `sample-data/` directory contains synthetic logs, metrics, and alerts for testing:
- Application logs with errors and warnings
- System metrics (CPU, memory, disk)
- Alert definitions and triggered alerts

## 🔍 API Endpoints

### Incident Analysis
```
POST /api/incidents/analyze
{
  "incidentId": "INC-001",
  "timeRange": {
    "start": "2024-01-01T00:00:00Z",
    "end": "2024-01-01T01:00:00Z"
  },
  "services": ["api-service", "database-service"]
}
```

### Response
```json
{
  "incidentId": "INC-001",
  "rootCause": "Database connection pool exhaustion",
  "confidence": 0.92,
  "affectedServices": ["api-service", "database-service"],
  "timeline": [...],
  "recommendations": [...],
  "summary": "..."
}
```

## 🤖 Agent Workflow

1. **Log Analyzer Agent**: Parses and analyzes application logs
2. **Metric Correlator Agent**: Correlates metrics with log events
3. **Anomaly Detector Agent**: Identifies unusual patterns
4. **Summary Writer Agent**: Generates human-readable summaries

## 📈 Evaluation

The system includes evaluation metrics:
- Root cause accuracy
- Time to resolution
- False positive rate
- Agent collaboration efficiency

## 🎯 Demo Scenarios

1. **Database Connection Pool Exhaustion**
2. **Memory Leak Detection**
3. **Network Latency Spike**
4. **Cascading Service Failures**

## 📝 License

MIT License

## 👥 Contributors

Built for the AI-Powered Incident Root Cause Analyzer Hackathon

## 🔗 Resources

- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Spring AI Documentation](https://docs.spring.io/spring-ai/reference/)