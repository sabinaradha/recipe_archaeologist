# 🏺 Recipe Archaeologist

> **Reconstruct lost recipes from ancient civilizations using a multi-agent AI system powered by LangGraph, Gemini, Retrieval-Augmented Generation (RAG), and Human-in-the-Loop (HITL) validation.**

<p align="center">

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python\&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Production-009688?logo=fastapi\&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react\&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5.x-3178C6?logo=typescript\&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-orange)
![Gemini](https://img.shields.io/badge/Gemini-2.5_Flash-8E75B2)
![License](https://img.shields.io/badge/License-MIT-green)

</p>

<p align="center">
  <a href="#-quick-start">Quick Start</a> •
  <a href="#-architecture">Architecture</a> •
  <a href="#-how-it-works">How It Works</a> •
  <a href="#-technology-stack">Tech Stack</a> •
  <a href="#-api-reference">API</a>
</p>

---

## ✨ What Makes This Project Interesting?

Recipe Archaeologist is not a traditional chatbot.

It is a **stateful multi-agent AI system** designed to recover, interpret, modernize, and validate recipes from historical culinary manuscripts.

Ancient cookbooks often contain:

* Missing measurements
* Obsolete ingredient names
* Ambiguous instructions
* Assumed cooking knowledge
* Potentially dangerous ingredients

Recipe Archaeologist solves these challenges through a collaborative workflow of specialized AI agents that:

🔍 Research historical sources

🧠 Reason about incomplete information

⚠️ Detect unsafe ingredients and practices

👤 Request human approval when confidence is low

📜 Produce modern, reproducible recipes with source attribution

The project demonstrates practical applications of:

* Multi-Agent AI Systems
* LangGraph Orchestration
* Retrieval-Augmented Generation (RAG)
* Human-in-the-Loop Workflows
* Vector Search
* AI Safety Validation
* Modern Full-Stack Development

---

# 📸 Application Preview

### When App runs successfully you will see

![System Architecture](assets/1.png)

### Home Page
![System Architecture](assets/2.png)

### Searching with food item

![System Architecture](assets/3.png)

### Agent Processing Request after submission

![System Architecture](assets/4.png)

### Backend log while Agents doing its job

![System Architecture](assets/5.png)

### Based on RAG - which checks Cookbook, it finds matching receipe

![System Architecture](assets/6.png)

![System Architecture](assets/7.png)

![System Architecture](assets/8.png)

---

# 🚀 Quick Start

## Prerequisites

Before running the application, ensure you have:

* Python 3.11+
* Node.js 18+
* Gemini API Key

---

## 1. Clone Repository

```bash id="9lkgri"
git clone https://github.com/your-username/recipe-archaeologist.git

cd recipe-archaeologist
```

---

## 2. Configure Environment Variables

Create a `.env` file inside the backend directory:

```bash id="i2qqxt"
cd backend

cp .env.example .env
```

Add your Gemini API key:

```env id="x7q34l"
GEMINI_API_KEY=your_gemini_api_key
```

---

## 3. Install Dependencies

### Backend

```bash id="5q3d8q"
cd backend

pip install -r requirements.txt
```

### Frontend

```bash id="lmg8hh"
cd frontend

npm install
```

---

## 4. Launch the Entire Application

Recipe Archaeologist includes a unified launcher (`app.py`) that automatically:

* Validates environment configuration
* Starts the FastAPI backend
* Starts the React frontend
* Streams logs from both services
* Simplifies local development

Run:

```bash id="8wo4mx"
python app.py
```

---

## 5. Access the Application

| Service               | URL                                |
| --------------------- | ---------------------------------- |
| Frontend              | http://localhost:5173              |
| Backend API           | http://localhost:8000              |
| Swagger Documentation | http://localhost:8000/docs         |
| OpenAPI Schema        | http://localhost:8000/openapi.json |

---

## Startup Flow

```text id="9n7wwt"
python app.py
        │
        ├── Validate Environment
        ├── Initialize Vector Store
        ├── Load Historical Cookbooks
        ├── Start FastAPI Backend
        ├── Start React Frontend
        └── Launch Development Environment
```

---

# 🎯 Problem Statement

Historical recipes rarely translate directly into modern cooking.

Challenges include:

* Non-standardized measurements
* Archaic culinary terminology
* Missing preparation details
* Historical ingredient substitutions
* Unsafe ingredients and cooking methods

Traditional search systems can retrieve information but cannot reliably reconstruct complete recipes.

Recipe Archaeologist bridges this gap by combining retrieval, reasoning, validation, and human oversight into a single workflow.

---

# 🏗️ Architecture

## High-Level Workflow

```text id="m69b3m"
User Request
      │
      ▼
┌─────────────────────┐
│  Research Agent     │
│  Historical RAG     │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Reasoning Agent    │
│ Recipe Generation   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Safety Agent      │
│ Risk Assessment     │
└──────────┬──────────┘
           │
           ▼
     HITL Decision
           │
           ▼
      Final Recipe
```

---

## Architecture Components

### 🔍 Research Agent

Responsible for gathering historical evidence.

#### Capabilities

* Semantic similarity search
* Historical passage retrieval
* Source attribution
* Context enrichment

#### Inputs

* User recipe request

#### Outputs

* Supporting cookbook passages
* Historical references
* Retrieval confidence score

---

### 🧠 Reasoning Agent

Responsible for transforming historical information into a usable recipe.

#### Capabilities

* Modernizing archaic language
* Estimating measurements
* Inferring cooking times
* Ingredient substitution
* Structured recipe generation

---

### ⚠️ Safety Agent

Responsible for identifying potentially harmful content.

#### Detects

* Toxic ingredients
* Unsafe herbs
* Lead-based sweeteners
* Historical preservation compounds
* Dangerous preparation techniques

---

### 👤 Human-in-the-Loop (HITL)

Provides manual oversight when uncertainty exists.

Triggers when:

* Confidence score < 70%
* Dangerous ingredients detected
* Historical evidence is insufficient
* Safety concerns require approval

---

# 🔄 How It Works

## Step 1 — User Query

Example:

```text id="llm8g2"
A Roman sweet made with honey, fresh cheese, and flour fried in lard
```

---

## Step 2 — Historical Retrieval

The Research Agent searches historical cookbook embeddings stored in ChromaDB.

Sources include:

* Apicius
* Forme of Cury
* Epulario

---

## Step 3 — Recipe Reconstruction

The Reasoning Agent:

* Interprets historical language
* Estimates missing measurements
* Generates modern cooking instructions

---

## Step 4 — Safety Validation

The Safety Agent evaluates:

* Ingredient safety
* Preparation methods
* Historical risks

---

## Step 5 — Human Review (If Required)

When confidence is low or safety concerns exist, the user is asked to review and approve the generated recipe.

---

## Step 6 — Final Output

The user receives:

* Modern recipe
* Ingredient list
* Cooking instructions
* Historical context
* Source references
* Safety notes

---

# 🧠 Retrieval-Augmented Generation (RAG)

## Knowledge Sources

The vector database is built from historical culinary texts.

| Source        | Description                  |
| ------------- | ---------------------------- |
| Apicius       | Ancient Roman cookbook       |
| Forme of Cury | Medieval English manuscript  |
| Epulario      | Renaissance Italian cookbook |

---

## Retrieval Pipeline

```text id="vh0e8j"
Historical Texts
        │
        ▼
Document Chunking
        │
        ▼
Gemini Embeddings
        │
        ▼
ChromaDB
        │
        ▼
Semantic Search
        │
        ▼
Relevant Context
```

---

# 🛠️ Technology Stack

## Frontend

| Technology | Purpose        |
| ---------- | -------------- |
| React 18   | User Interface |
| TypeScript | Type Safety    |
| Vite       | Build Tool     |
| CSS3       | Styling        |

---

## Backend

| Technology   | Purpose     |
| ------------ | ----------- |
| FastAPI      | REST API    |
| Uvicorn      | ASGI Server |
| Pydantic v2  | Validation  |
| Python 3.11+ | Runtime     |

---

## AI Layer

| Technology           | Purpose             |
| -------------------- | ------------------- |
| LangChain            | LLM Integration     |
| LangGraph            | Agent Orchestration |
| Gemini 2.5 Flash     | Reasoning Model     |
| Gemini Embedding 001 | Embedding Model     |

---

## Data Layer

| Technology            | Purpose         |
| --------------------- | --------------- |
| ChromaDB              | Vector Database |
| MemorySaver           | Workflow State  |
| Local Cookbook Corpus | Knowledge Base  |

---

# 📂 Project Structure

```text id="m2pjm3"
recipe_archaeologist/
│
├── app.py
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── services/
│   │   ├── routers/
│   │   ├── models/
│   │   ├── data/
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
└── README.md
```

---

# 🔌 API Reference

| Method | Endpoint                  | Description                   |
| ------ | ------------------------- | ----------------------------- |
| POST   | `/api/recipe/start`       | Start reconstruction workflow |
| GET    | `/api/recipe/status/{id}` | Get workflow state            |
| GET    | `/api/recipe/draft/{id}`  | Retrieve draft recipe         |
| POST   | `/api/recipe/hitl/{id}`   | Submit HITL feedback          |
| GET    | `/api/recipe/final/{id}`  | Retrieve final recipe         |
| GET    | `/api/recipe/chain/{id}`  | Retrieve execution trace      |

---

# 🧪 Example Prompts

### Roman Dessert

```text id="r54lzc"
A Roman sweet made with honey, fresh cheese, and flour fried in lard
```

### Medieval Gingerbread

```text id="4r24m7"
A medieval English gingerbread with honey and saffron
```

### Renaissance Confection

```text id="ck88jm"
An Italian almond confection shaped like fruit
```

### Ancient Soup

```text id="jlwmg6"
A barley broth containing lentils, chickpeas, and aromatic herbs
```

---

# 🔒 Safety Philosophy

Historical authenticity should never override modern food safety.

The Safety Agent always has authority to:

* Flag unsafe ingredients
* Escalate uncertain outputs
* Require human approval
* Prevent dangerous recommendations

Human oversight remains the final decision-maker.

---

# 🚀 Future Roadmap

* Persistent Vector Storage
* LangSmith Observability
* Streaming Agent Execution
* Docker Support
* Kubernetes Deployment
* Authentication & User Accounts
* Historical Ingredient Ontology
* Multi-Language Cookbook Support
* PDF Recipe Export
* Advanced Agent Analytics

---

# 🤝 Contributing

Contributions are welcome.

Potential contribution areas:

* Historical datasets
* Agent optimization
* Prompt engineering
* Safety validation rules
* Frontend improvements
* Infrastructure enhancements

---

# 📄 License

MIT License

---

<p align="center">
Built with ❤️ using FastAPI, LangGraph, Gemini, ChromaDB, React, and TypeScript.
</p>