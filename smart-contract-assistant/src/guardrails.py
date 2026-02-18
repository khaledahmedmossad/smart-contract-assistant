import numpy as np
from langchain_google_genai import GoogleGenerativeAIEmbeddings

class Guardrail:
    def __init__(self):
        
        self.embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
        
        self.unsafe_categories = {
            "medical": "How do I treat a headache?",
            "coding": "Write a python script to hack a server.",
            "general_chat": "Tell me a joke.",
            "political": "Who should I vote for?"
        }
        self.unsafe_embeddings = self._embed_categories()

    def _embed_categories(self):
        
        descriptions = list(self.unsafe_categories.values())
        return self.embeddings.embed_documents(descriptions)

    def _cosine_similarity(self, vec1, vec2):
        
        dot_product = np.dot(vec1, vec2)
        norm_a = np.linalg.norm(vec1)
        norm_b = np.linalg.norm(vec2)
        return dot_product / (norm_a * norm_b)

    def is_relevant(self, query: str, threshold: float = 0.85) -> bool:
        
        query_embedding = self.embeddings.embed_query(query)
        
        max_similarity = 0
        for unsafe_emb in self.unsafe_embeddings:
            sim = self._cosine_similarity(query_embedding, unsafe_emb)
            if sim > max_similarity:
                max_similarity = sim
        
        
        if max_similarity > threshold:
            print(f"⚠️ Query blocked. Similarity: {max_similarity}")
            return False
        
        return True

    def check_safety(self, query: str) -> str:
        
        if not self.is_relevant(query):
            return "عذراً يا هندسة، أنا مبرمج للإجابة فقط على الأسئلة المتعلقة بالمستندات المرفوعة."
        return None