import os
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain

def load_vector_store(vector_store_path: str = "vectorstore"):
    if not os.path.exists(vector_store_path):
        raise FileNotFoundError(f"المسار {vector_store_path} غير موجود. شغل ملف ingestion أولاً.")
    
    
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    
    vector_store = FAISS.load_local(
        vector_store_path, 
        embeddings, 
        allow_dangerous_deserialization=True
    )
    return vector_store

def get_rag_chain(vector_store_path: str = "vectorstore"):
    vector_store = load_vector_store(vector_store_path)
    retriever = vector_store.as_retriever(search_kwargs={"k": 5})

    
    llm = ChatGoogleGenerativeAI(
        model="gemini-3-flash-preview",
        temperature=0.2
    )

    system_prompt = (
        "You are a helpful assistant. Answer based only on the following context:\n\n"
        "{context}"
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}"),
    ])

    question_answer_chain = create_stuff_documents_chain(llm, prompt)
    rag_chain = create_retrieval_chain(retriever, question_answer_chain)

    return rag_chain