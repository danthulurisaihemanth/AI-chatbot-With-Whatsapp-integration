# 🩺 MediGenius: AI Medical Assistant

[![Medical AI Assistant Demo](https://github.com/user-attachments/assets/c28917fd-c518-47df-a385-9b38dff54db9)](https://github.com/user-attachments/assets/c28917fd-c518-47df-a385-9b38dff54db9)

---

## 🎯 Objective
Built an enterprise-grade, LangGraph-powered Multi-Agent Medical AI Assistant capable of delivering compassionate, doctor-like responses with real-time reasoning and dynamic fallback logic. The system integrates Planner, LLM, RAG Retriever, Wikipedia, DuckDuckGo, Executor, and Explanation Agents in a stateful orchestration pipeline, enabling context-aware decision-making and intelligent tool routing. Implemented RAG using medical PDFs with PyPDFLoader, HuggingFaceEmbeddings, and Chroma for fast, accurate retrieval, and leveraged ChatGroq (GPT-OSS-120B) for empathetic, natural-language responses. Designed with short-term memory, multi-stage planning, and adaptive fallback mechanisms, ensuring robust, production-ready performance suitable for real-world medical consultation use cases.  A comprehensive evaluation suite with accuracy metrics and unit tests ensures reliability as the system evolves.

---

## 🌍 Real-World Use Cases

1. **Rural Health Access**
   Providing preliminary medical advice in rural or underserved areas where certified doctors may not be immediately available.

2. **Mental Health First Aid**
   Offering supportive conversations for users dealing with stress, anxiety, or medical confusion.

3. **Patient Pre-screening**
   Collecting and analyzing symptoms before a user visits a doctor, reducing clinical workload.

4. **Home Care Guidance**
   Guiding patients and caregivers on medication usage, symptoms, or recovery advice.

5. **Educational Assistant**
   Helping medical students or patients understand medical topics in simpler language.

---

## 🚀 Features

* 🤖 **Doctor-like medical assistant** with empathetic, patient-friendly communication
* 🧠 **LLM-powered primary response** engine using ChatGroq (GPT-OSS-120B)
* 📚 **RAG (Retrieval-Augmented Generation)** from indexed medical PDFs using PyPDFLoader + HuggingFace Embeddings + ChromaDB
* 🗺️ **Planner Agent** for intelligent tool selection and decision-making
* 🌐 **Wikipedia fallback** for general medical knowledge retrieval
* 🔎 **DuckDuckGo fallback** for up-to-date or rare medical information
* 🗂️ **Vector database (ChromaDB)** with persistent cosine-similarity search
* 🧩 **Multi-agent orchestration** via LangGraph with Planner, Retriever, Executor, and Explanation agents
* 💬 **Short-term conversation memory** for context-aware responses
* 🔄 **Dynamic fallback chain** ensuring robust answers even in edge cases
* 📜 **Conversation logging** for traceability and debugging
* 🧪 **Built-in testing & evaluation framework** with pytest scripts and accuracy measurement
* ⚡ **Production-ready modular design** for integration into healthcare chat systems
* 🔒 **Rest API** for integration with other systems
* 🐳 **Dockerized deployment** for consistent environment and easy scaling
* 🌐 **Flask backend** with **custom HTML, CSS, and JavaScript** frontend for smooth UX
* 🔁 **CI/CD pipeline integration** for automated testing and deployment
* 🎤 **Voice Input/Output** - Speak your questions and listen to responses in 15 languages
* 🌍 **Multilingual Support** - Communicate in English, Spanish, French, German, Hindi, Bengali, Chinese, Japanese, Korean, Arabic, Portuguese, Russian, Italian, Turkish, Vietnamese

---

## 🗂️ Technical Stack

| **Category**               | **Technology/Resource**                                                                                   |
|----------------------------|----------------------------------------------------------------------------------------------------------|
| **Core Framework**         | LangChain, LangGraph                                                                                      |
| **Multi-Agent Orchestration** | Planner Agent, LLM Agent, Retriever Agent, Wikipedia Agent, DuckDuckGo Agent, Executor Agent, Explanation Agent |
| **LLM Provider**           | Groq (GPT-OSS-120B)                                                                                       |
| **Embeddings Model**       | HuggingFace (sentence-transformers/all-MiniLM-L6-v2)                                                     |
| **Vector Database**        | ChromaDB (cosine similarity search)                                                                      |
| **Document Processing**    | PyPDFLoader (PDF), RecursiveCharacterTextSplitter                                                        |
| **Search Tools**           | Wikipedia API, DuckDuckGo Search                                                                          |
| **Conversation Flow**      | State Machine (LangGraph) with multi-stage fallback logic                                                |
| **Medical Knowledge Base** | Domain-specific medical PDFs + Wikipedia medical content                                                 |
| **Backend**                | Flask (REST API + application logic)                                                                     |
| **Frontend**               | Custom HTML, CSS, JavaScript UI                                                                           |
| **Deployment**             | Docker (containerized), Local Development, Production-ready build                                        |
| **CI/CD**                  | GitHub Actions (automated testing & deployment)                                                          |
| **Environment Management** | python-dotenv (environment variables)                                                                    |
| **Logging & Monitoring**   | Console + file logging with full traceback                                                               |
| **Hosting**                | Render                                                                                                   |
| **Tunneling**              | ngrok (for WhatsApp webhook development)                                                                 |

---

## 🗂️ Folder Structure

```
MediGenius/
├── .github/
│   └── workflows/
│       └── main.yml
│
├── agents/
│   ├── __init__.py
│   ├── duckduckgo_agent.py
│   ├── executor_agent.py
│   ├── explanation_agent.py
│   ├── llm_agent.py
│   ├── memory_agent.py
│   ├── planner_agent.py
│   ├── retriever_agent.py
│   └── wikipedia_agent.py
│ 
├── core/
│   ├── __init__.py
│   ├── langgraph_workflow.py
│   └── state.py
│
├── data/
│   └── medical_book.pdf
│
├──── medical_db/
│   └── chroma.sqlite3
│
├── notebook/
│   └── experiment.ipynb
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
│
├── templates/
│   ├── base.html
│   └── index.html
│
├── tests/
│   └── test_app.py
│
├── tools/
│   ├── __init__.py
│   ├── llm_client.py
│   ├── pdf_loader.py
│   └── vector_store.py
│
├── .gitignore
├── api.py
├── app.png
├── app.py
├── demo.mp4
├── Dockerfile
├── LICENSE
├── main.py
├── README.md
├── render.yaml
├── requirements.txt
└── setup.py
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.10+
- Git
- ngrok account (for WhatsApp integration)

### Local Development Setup

1. **Clone the repository**
```bash
git clone https://github.com/your-username/MediGenius.git
cd MediGenius
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
Create a `.env` file in the root directory:
```env
# Groq API Key
GROQ_API_KEY=your_groq_api_key_here

# Twilio Credentials (for WhatsApp)
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=your_twilio_whatsapp_number

# ngrok Auth Token (optional, for persistent tunnels)
NGROK_AUTH_TOKEN=your_ngrok_auth_token
```

5. **Add medical PDF**
Place your medical PDF file in the `data/` directory as `medical_book.pdf`

6. **Initialize vector database**
```bash
python -c "from tools.vector_store import initialize_vectorstore; initialize_vectorstore()"
```

7. **Test voice features (optional)**
Open `test_voice_feature.html` in your browser to test voice input/output capabilities.

### Running the Application

#### Local Development
```bash
python app.py
```
Access at: http://localhost:5000

#### With ngrok (for WhatsApp)
```bash
python run_with_ngrok.py
```
This will:
- Start the Flask app on port 5000
- Create a public ngrok tunnel
- Display the public URL for Twilio webhook configuration

### WhatsApp Integration Setup

1. **Get ngrok URL** from the terminal output when running `run_with_ngrok.py`

2. **Configure Twilio WhatsApp Sandbox**
   - Go to Twilio Console → WhatsApp → Sandbox
   - Set webhook URL: `https://your-ngrok-url.ngrok.io/whatsapp`
   - Method: `POST`

3. **Test WhatsApp Integration**
   - Send "join" message to your Twilio WhatsApp number
   - Start chatting with medical questions!

### Alternative: Manual ngrok Setup

If you prefer to run ngrok separately:

```bash
# Terminal 1: Start ngrok
ngrok http 5000

# Terminal 2: Start Flask app
python app.py
```

### ngrok URL Persistence

**Free Tier (Current):**
- URL changes every time you restart ngrok
- Not suitable for production Twilio webhooks

**With Auth Token (Recommended for Development):**
1. Sign up at https://ngrok.com
2. Get your auth token from https://dashboard.ngrok.com/get-started/your-authtoken
3. Add to `.env`: `NGROK_AUTH_TOKEN=your_token_here`
4. URLs become more stable but still change on restart

**For Persistent URLs (Production):**
- Use ngrok paid plans for reserved domains
- Or deploy to Render/Railway for permanent URLs
- Update Twilio webhooks accordingly

### Helper Scripts

- `run_with_ngrok.py`: Automatically starts both Flask app and ngrok tunnel
- `setup_twilio.py`: Helps configure Twilio webhook URL

### Docker Deployment
```bash
docker build -t medigenius .
docker run -p 5000:5000 medigenius
```

---

## � Testing & Evaluation

Automated tests and evaluation scripts help ensure the assistant behaves as expected.

### Unit Tests
Run the pytest suite to validate core functionality:
```bash
pytest tests/test_app.py
python test_multilingual.py          # validates multilingual responses
```

### Evaluation Script
A comprehensive accuracy evaluation is available under `evaluation/run_evaluation.py`.
It iterates through a labelled medical question dataset and reports overall and category-based accuracy.

```bash
python evaluation/run_evaluation.py
```

Results are saved as `evaluation_results_YYYYMMDD_HHMMSS.json` and include breakdowns by difficulty and category.

---

## �🧱 Project Architecture

```mermaid
graph TD
    A[User Question] --> B[Input Parser]
    B --> C{Medical Keywords?}
    C -->|Yes| D[LLM First Response]
    C -->|No| D
    D --> E[Confidence Check]
    E -->|High Confidence| F[Direct Answer]
    E -->|Low Confidence| G[VectorDB Search]
    G --> H[Medical PDF Context]
    H --> I[Augmented Generation]
    I --> J[Final Answer]
    F --> J
    G -->|Insufficient Data| K[Wikipedia Search]
    K --> L[Wiki Context]
    L --> I
    G -->|Insufficient Data| M[DuckDuckGo Search]
    M --> N[Web Context]
    N --> I

    style A fill:#ff9,stroke:#333
    style B fill:#c9f,stroke:#333
    style C fill:#f96,stroke:#333
    style D fill:#6cf,stroke:#333
    style H fill:#9f9,stroke:#333
    style L fill:#9f9,stroke:#333
    style N fill:#9f9,stroke:#333
    style J fill:#f9f,stroke:#333
```

---

## **API Endpoints**

## Base URL
`http://localhost:8000`

## Endpoints

### POST /chat
Process a medical question and return AI response

**Request:**
```http
POST /chat HTTP/1.1
Content-Type: application/json
Host: localhost:8000

{
  "message": "What are diabetes symptoms?",
  "conversation_id": "optional_existing_id"
}
```

**Parameters:**
- `message` (required): The medical question to process
- `conversation_id` (optional): Existing conversation ID for context

**Response:**
```json
{
  "response": "Diabetes symptoms include increased thirst, frequent urination...",
  "timestamp": "12:30",
  "conversation_id": "20240615123045"
}
```

**Status Codes:**
- 200: Successful response
- 400: Invalid request (missing message)
- 500: Internal server error

## Example Usage

### Starting a new conversation:
```http
POST /chat
{
  "message": "What causes migraines?"
}
```

Response:
```json
{
  "response": "Migraines may be caused by genetic factors, environmental triggers...",
  "timestamp": "14:25",
  "conversation_id": "20240615142500"
}
```

---

## 🧭 Future Improvements

- 🎙️ ~~Add voice input/output~~ ✅ **COMPLETED**
- 🗣️ Add voice commands (e.g., "Clear chat", "Repeat")
- 🎯 Continuous conversation mode with wake word
- 🖼️ Add image upload for reports or prescriptions
- 🧬 Integrate with real-time medical APIs (e.g., WebMD)
- 🔐 Add user authentication & role-based chat memory
- 📊 Voice-based symptom checker
- 🏥 Integration with smart speakers (Alexa, Google Home)

---
---

## 📌 License
MIT License. Free to use with credit.