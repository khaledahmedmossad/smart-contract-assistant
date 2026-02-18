import os
import glob
import time
from typing import List
from langchain_community.document_loaders import PyMuPDFLoader, Docx2txtLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from dotenv import load_dotenv

# تحميل المتغيرات البيئية
load_dotenv()

def load_documents(source_dir: str) -> List[Document]:
    """
    تحميل ملفات PDF و DOCX من الفولدر.
    """
    documents = []
    
    # تحميل PDFs
    for file_path in glob.glob(os.path.join(source_dir, "*.pdf")):
        try:
            loader = PyMuPDFLoader(file_path)
            documents.extend(loader.load())
            print(f"✅ Loaded PDF: {file_path}")
        except Exception as e:
            print(f"❌ Error loading PDF {file_path}: {e}")

    # تحميل DOCX
    for file_path in glob.glob(os.path.join(source_dir, "*.docx")):
        try:
            loader = Docx2txtLoader(file_path)
            documents.extend(loader.load())
            print(f"✅ Loaded DOCX: {file_path}")
        except Exception as e:
            print(f"❌ Error loading DOCX {file_path}: {e}")
            
    return documents

def chunk_documents(documents: List[Document], chunk_size: int = 1000, chunk_overlap: int = 100) -> List[Document]:
    """
    تقسيم المستندات لقطع صغيرة (Chunks).
    """
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    chunks = text_splitter.split_documents(documents)
    print(f" Split {len(documents)} documents into {len(chunks)} chunks.")
    return chunks

def create_vector_store(chunks: List[Document], vector_store_path: str = "vectorstore"):
    """
    تحويل القطع لـ Vectors وحفظها محلياً.
    """
    if not chunks:
        print("⚠️ No chunks to index.")
        return

    try:
        
        embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
        
        vector_store = None
        
        # التعديل 2: تحسين السرعة (Batches أكبر وتأخير أقل)
        batch_size = 20  # معالجة 20 قطعة في المرة
        delay = 1        # انتظار ثانية واحدة فقط
        
        total_batches = (len(chunks) + batch_size - 1) // batch_size
        print(f"🚀 Processing {len(chunks)} chunks in {total_batches} batches...")
        
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            current_batch_num = (i // batch_size) + 1
            print(f"⏳ Processing batch {current_batch_num}/{total_batches}...")
            
            if vector_store is None:
                vector_store = FAISS.from_documents(batch, embeddings)
            else:
                vector_store.add_documents(batch)
            
            time.sleep(delay)
            
        vector_store.save_local(vector_store_path)
        print(f"✅ Vector store saved to {vector_store_path}")
    except Exception as e:
        print(f"❌ Error creating vector store: {e}")

if __name__ == "__main__":
    SOURCE_DIR = "data"
    VECTOR_STORE_PATH = "vectorstore"
    
    docs = load_documents(SOURCE_DIR)
    if docs:
        chunks = chunk_documents(docs)
        create_vector_store(chunks, VECTOR_STORE_PATH)
    else:
        print("❌ No documents found in data directory.")