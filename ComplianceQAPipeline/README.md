# 🎥 Brand Guardian – AI Compliance Audit Pipeline

An end-to-end **AI-powered compliance auditing system** that analyzes video content and detects potential brand or regulatory violations using **Azure AI, LangGraph, and LLM reasoning**.

The pipeline downloads a video, extracts insights using **Azure Video Indexer**, searches a **policy knowledge base**, and generates a **compliance audit report using GPT-4o**.

---

# 🚀 Features

* 📥 Download videos directly from YouTube
* 🎬 Automatic video indexing using **Azure Video Indexer**
* 📝 Extract **transcript, OCR text, and metadata**
* 🔎 Retrieve compliance rules using **Azure AI Search**
* 🧠 Perform reasoning using **Azure OpenAI GPT-4o**
* 📊 Generate a structured **Compliance Audit Report**
* 🔁 Graph-based workflow orchestration using **LangGraph**
* ☁️ Fully integrated with **Azure AI ecosystem**

---

# 🏗️ Architecture

```
YouTube Video
      ↓
yt-dlp Downloader
      ↓
Azure Video Indexer
      ↓
Transcript + OCR Extraction
      ↓
Azure AI Search (Policy Knowledge Base)
      ↓
Azure OpenAI Embeddings
      ↓
Vector Search
      ↓
GPT-4o Compliance Analysis
      ↓
Compliance Audit Report
```

---

# 📂 Project Structure

```
ComplianceQAPipeline
│
├── backend
│   ├── data
│   ├── scripts
│   ├── src
│   │   ├── connectors
│   │   ├── graph
│   │   ├── services
│   │   └── utils
│   └── tests
│
├── .env
├── Dockerfile
├── main.py
├── pyproject.toml
├── requirements.txt
└── README.md
```

---

# ⚙️ Technologies Used

### AI / LLM

* Azure OpenAI (GPT-4o)
* Azure OpenAI Embeddings (`text-embedding-3-small`)
* LangChain
* LangGraph

### Azure Services

* Azure Video Indexer
* Azure AI Search
* Azure Storage
* Azure Application Insights

### Backend

* Python
* yt-dlp
* HTTPX
* Requests

### Observability

* LangSmith Tracing
* Azure Monitoring

---

# 🔑 Environment Variables

Create a `.env` file in the project root.

```
AZURE_SUBSCRIPTION_ID=
AZURE_RESOURCE_GROUP=
AZURE_VI_NAME=
AZURE_VI_LOCATION=
AZURE_VI_ACCOUNT_ID=

AZURE_OPENAI_API_KEY=
AZURE_OPENAI_ENDPOINT=
AZURE_OPENAI_API_VERSION=
AZURE_OPENAI_CHAT_DEPLOYMENT=gpt-4o
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-3-small

AZURE_SEARCH_ENDPOINT=
AZURE_SEARCH_API_KEY=
AZURE_SEARCH_INDEX_NAME=

AZURES_STORAGE_CONNECTION_STRING=
```

---


# 📊 Example Output

```
Compliance Audit Report

Video ID : vid_12345
Status : FAIL

[VIOLATIONS DETECTED]
- [HIGH] [Brand Misuse] : Unauthorized logo placement

[FINAL SUMMARY]
The video contains content that violates brand compliance policies.
```

---

# 🔄 Workflow

1. Download video from YouTube
2. Upload to Azure Video Indexer
3. Extract transcript and OCR insights
4. Query compliance knowledge base
5. Generate embeddings
6. Perform vector search
7. Analyze using GPT-4o
8. Produce compliance report

---

# 📈 Future Improvements

* Real-time streaming analysis
* Batch video compliance scanning
* Azure Event Grid automation
* Automated report dashboards
* Multilingual compliance detection
* Adding observability framework OpenTelemetry


---

# 🧪 Testing

```
pytest backend/tests
```

---

# 🐳 Docker Support

```
docker build -t brand-guardian .
docker run brand-guardian
```

---

# 📌 Use Cases

* Brand compliance monitoring
* Advertising regulation audits
* Media content moderation
* Corporate policy enforcement

---

# 👨‍💻 Author

**Anubhav Singh**

AI / Data Engineering Enthusiast
Focused on **AI Systems, Data Engineering, and LLM Applications**

---

# ⭐ Acknowledgements

* Microsoft Azure AI
* LangChain
* LangGraph
* OpenAI
