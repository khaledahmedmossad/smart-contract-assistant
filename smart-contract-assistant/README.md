# Smart Contract Summary & Q&A Assistant

A local RAG-based assistant for analyzing smart contracts and legal documents using NVIDIA AI Endpoints.

## Features
- **Document Ingestion**: Supports PDF and DOCX files.
- **RAG Pipeline**: Retrieves relevant clauses using NVIDIA Embeddings and FAISS.
- **Q&A**: Answers questions based on valid context using Llama 3 (via NVIDIA API).
- **Guardrails**: Filters out off-topic queries (medical, coding, etc.).
- **Interactive UI**: Gradio-based web interface for easy file upload and chatting.

## Prerequisites
- Python 3.10+
- Google AI Endpoints API Key

## Setup

1.  **Clone the repository**:
    ```bash
    git clone <repository_url>
    cd smart-contract-assistant
    ```

2.  **Create a virtual environment**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure Environment**:
    Create a `.env` file in the root directory and add your Google AI API key:
    ```env
    GOOGLE_API_KEY=...
    ```

## Usage

1.  **Start the Application**:
    ```bash
    # Double-click 'start_app.command' in the folder
    # OR run in terminal:
    ./start_app.command
    ```
    This will launch the Gradio interface at `http://localhost:8000`.

2.  **Upload Contracts**:
    - Go to the "Upload Documents" tab.
    - Upload your PDF or DOCX files.
    - Click "Process Documents" to ingest and index them.

3.  **Ask Questions**:
    - Switch to the "Chat" tab.
    - Ask questions like "What are the payment terms?" or "How can I terminate the agreement?".
    - The assistant will provide answers with citations.

## Project Structure
- `data/`: Storage for uploaded documents.
- `vectorstore/`: Local FAISS index.
- `src/`: Core logic modules.
    - `ingestion.py`: Document loading and chunking.
    - `rag_engine.py`: Retrieval and generation.
    - `guardrails.py`: Safety filters.
- `app.py`: FastAPI and Gradio entry point.

## Evaluation
The system uses RAG metrics (Faithfulness, Answer Relevance) to ensure high-quality responses.
