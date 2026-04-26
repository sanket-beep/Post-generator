# AI Agentic Content Automation Pipeline

An autonomous content-generation workflow built using LangGraph that converts raw Google Docs notes into polished markdown posts with AI-generated visuals.

The system automatically monitors a Google Drive folder, extracts unstructured notes, generates structured LinkedIn-style content using LLMs, creates contextual images, and uploads finalized assets back to Google Drive.

---

# Features

- Google Drive integration
- Automatic Google Docs ingestion
- Unstructured note understanding
- AI-generated LinkedIn-style posts
- AI-generated visual diagrams/images
- Markdown generation
- Automated Drive uploads
- Folder lifecycle management
- Typed structured outputs using Pydantic
- Graph-based orchestration using LangGraph

---

# Workflow

```text
ReadyToPost (Google Drive Folder)
        ↓
Download Google Doc
        ↓
Clean Raw Notes
        ↓
Extract Topic + Key Insights
        ↓
Generate LinkedIn-style Post
        ↓
Generate Image Prompt
        ↓
Generate AI Image
        ↓
Create Markdown File
        ↓
Upload Markdown + Image to Google Drive
        ↓
Move Original Doc → Posted Folder
```

---

# Architecture

Built using LangGraph node-based orchestration.

```text
cleaner
   ↓
understanding
   ↓
post_generator
   ↓
image_prompt
   ↓
generate_image
   ↓
save_image
   ↓
markdown_writer
   ↓
drive_upload
   ↓
validator
```

---

# Tech Stack

- Python
- LangGraph
- LangChain
- OpenAI API
- Google Drive API
- Pydantic

---

# Project Structure

```bash
.
├── main.py
├── post_generation_agent.py
├── drive_operations.py
├── requirements.txt
├── credentials.json
├── token.pkl
├── Posts/
└── README.md
```

---

# Google Drive Folder Setup

Create three folders in Google Drive:

- ReadyToPost
- Posts
- Posted

Update folder IDs in the code:

```python
READY_FOLDER = "YOUR_FOLDER_ID"
POSTS_FOLDER = "YOUR_FOLDER_ID"
POSTED_FOLDER = "YOUR_FOLDER_ID"
```

---

# Setup

## 1. Clone Repository

```bash
git clone <repo_url>
cd project
```

---

## 2. Create Virtual Environment

```bash
python -m venv venv
```

Activate:

### Windows

```bash
venv\Scripts\activate
```

### Mac/Linux

```bash
source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Configure OpenAI API Key

Set environment variable:

### Windows

```bash
set OPENAI_API_KEY=your_key
```

### Mac/Linux

```bash
export OPENAI_API_KEY=your_key
```

---

## 5. Configure Google Drive API

- Create Google Cloud Project
- Enable Google Drive API
- Create OAuth Desktop Credentials
- Download credentials.json

Place it in project root.

---

# Running the Project

```bash
python main.py
```

---

# Output Example

```text
Posts/
   chains_in_langchain/
      chains_in_langchain.md
      chains_in_langchain.png
```

---

# Future Improvements

- LinkedIn auto-posting
- Multi-agent review system
- RAG integration
- Human approval workflow
- Analytics feedback loop
- Multi-platform publishing

---

# Motivation

This project explores how agentic workflows can autonomously transform raw knowledge into structured, publishable content pipelines using LLM orchestration.

---

# License

MIT License
