# RepoAnalyzer

A GitHub Repository RAG Analyzer. Paste any public GitHub repository URL to get a quick analysis of its structure, libraries, datasets and models, and then ask questions about its code in a chat powered by Retrieval-Augmented Generation (RAG).

![Dashboard](dashboard.jpeg)
![Chat](chat.jpeg)
## Features

- **Repository analysis**: stars, forks, dates, repo size, Python and notebook file counts, total lines of code, libraries from `requirements.txt`, datasets, models, and language breakdown.
- **Best accuracy detection**: finds accuracy values written in Python code.
- **Code Q&A chat**: asks questions about the repository's code, with the most relevant files and relevance scores shown for each answer.
- **Persistent session**: chat history and analysis survive a page refresh (saved in the browser).

## Tech Stack

- **Backend**: Python, FastAPI, Uvicorn, PyGithub, ChromaDB, sentence-transformers (`all-MiniLM-L6-v2`), Groq API
- **Frontend**: React, TypeScript, Vite, Axios, react-markdown

## How It Works

1. The backend fetches the repository with the GitHub API and collects its code files.
2. Code files are split and stored as vectors in ChromaDB.
3. When a question is asked, the most relevant code is retrieved by semantic search.
4. The retrieved code is sent to an LLM on Groq, which writes the answer.

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- A free Groq API key from [console.groq.com](https://console.groq.com)

### Backend

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Start the server:

```bash
python -m uvicorn main:app --reload
```

The API runs at `http://localhost:8000`, and interactive docs are at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

## Project Structure

```
├── main.py            # FastAPI app and endpoints
├── analyzer.py        # GitHub repository analysis
├── rag_handler.py     # Indexing, semantic search and answer generation
├── requirements.txt   # Python dependencies
└── frontend/          # React + TypeScript UI
    └── src/
        ├── App.tsx
        └── components/
            ├── Dashboard.tsx
            ├── Chat.tsx
            └── Navbar.tsx
```


## License

MIT
