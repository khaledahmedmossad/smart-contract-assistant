import os
import shutil
from fastapi import FastAPI
import gradio as gr
from dotenv import load_dotenv
from src.ingestion import load_documents, chunk_documents, create_vector_store
from src.rag_engine import get_rag_chain
from src.guardrails import Guardrail

load_dotenv()

app = FastAPI(
    title="Smart Contract Assistant",
    version="1.0",
    description="A RAG-based assistant for analyzing smart contracts."
)

# Global variables
rag_chain = None
guardrail = Guardrail()

def archive_old_data():
    """
    Moves existing files from data/ to data_archive/ to prevent re-indexing.
    """
    data_dir = "data"
    archive_dir = "data_archive"
    
    if not os.path.exists(data_dir):
        return

    files = os.listdir(data_dir)
    if not files:
        return
        
    os.makedirs(archive_dir, exist_ok=True)
    print(f"Archiving {len(files)} old files to {archive_dir}...")
    
    for filename in files:
        src = os.path.join(data_dir, filename)
        dst = os.path.join(archive_dir, filename)
        shutil.move(src, dst)


archive_old_data()

def process_files(files):
    """
    Ingests file(s) and creates a vector store.
    """
    global rag_chain
    if not files:
        return "No files uploaded."
    
    
    data_dir = "data"
    os.makedirs(data_dir, exist_ok=True)
    
    saved_files = []
    for file in files:
        file_path = file.name
        filename = os.path.basename(file_path)
        dest_path = os.path.join(data_dir, filename)
        shutil.copy(file_path, dest_path)
        saved_files.append(dest_path)
    
    
    try:
        docs = load_documents(data_dir)
        if not docs:
            return "No text could be extracted from the uploaded files."
            
        chunks = chunk_documents(docs)
        create_vector_store(chunks)
        
        
        rag_chain = get_rag_chain()
        
        return f"Successfully processed {len(saved_files)} files. created {len(chunks)} chunks and updated the Knowledge Base."
    except Exception as e:
        return f"Error during ingestion: {str(e)}"

def chat_interface(message, history):
    
    global rag_chain
    
    if not rag_chain:
        return "Please upload documents first to initialize the knowledge base."
    
    
    safety_msg = guardrail.check_safety(message)
    if safety_msg:
        return safety_msg 
    
    try:
        response = rag_chain.invoke({"input": message})
        answer = response["answer"]
        
        # Format citations
        if "source_documents" in response:
            sources = set([doc.metadata.get("source", "Unknown") for doc in response["source_documents"]])
            citation_str = "\n\n**Sources:**\n" + "\n".join([f"- {s}" for s in sources])
            answer += citation_str
            
        return answer
    except Exception as e:
        return f"Error generating answer: {str(e)}"

# Gradio Interface
with gr.Blocks(title="Smart Contract Assistant") as demo:
    gr.Markdown("# Smart Contract Summary & Q&A Assistant")
    
    with gr.Tab("Upload Documents"):
        gr.Markdown("Upload PDF or DOCX contracts to analyze.")
        file_input = gr.File(file_count="multiple", file_types=[".pdf", ".docx", ".txt"])
        upload_button = gr.Button("Process Documents")
        upload_output = gr.Textbox(label="Status")
        
        upload_button.click(fn=process_files, inputs=file_input, outputs=upload_output)
    
    with gr.Tab("Chat"):
        gr.ChatInterface(fn=chat_interface)

app = gr.mount_gradio_app(app, demo, path="/")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
