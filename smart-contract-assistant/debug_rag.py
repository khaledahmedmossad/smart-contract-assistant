import os
from src.rag_engine import get_rag_chain
from dotenv import load_dotenv

load_dotenv()

try:
    rag_chain = get_rag_chain()
    print("RAG Chain created successfully.")
    
    response = rag_chain.invoke({"input": "Hello"})
    print(f"Response keys: {response.keys()}")
    print(f"Full response: {response}")
except Exception as e:
    print(f"Error: {e}")
