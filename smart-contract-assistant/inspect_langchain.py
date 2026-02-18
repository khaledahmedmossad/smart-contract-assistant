import os
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate

# معالجة استيراد السلاسل (Chains) لضمان العمل مع مختلف إصدارات LangChain
try:
    from langchain.chains import create_retrieval_chain
    from langchain.chains.combine_documents import create_stuff_documents_chain
except ImportError:
    try:
        from langchain.chains.retrieval import create_retrieval_chain
        from langchain.chains.combine_documents import create_stuff_documents_chain
    except ImportError:
        # حل احتياطي للإصدارات الأحدث جداً
        try:
            from langchain_classic.chains import create_retrieval_chain
            from langchain_classic.chains.combine_documents import create_stuff_documents_chain
        except ImportError:
            raise ImportError("Could not import 'create_retrieval_chain'. Please check your langchain installation.")

def load_vector_store(vector_store_path: str = "vectorstore"):
    """
    تحميل مخزن الفيكتور (FAISS) والتأكد من وجوده.
    """
    if not os.path.exists(vector_store_path):
        raise FileNotFoundError(f"المسار {vector_store_path} غير موجود. تأكد من تشغيل ملف ingestion أولاً يا هندسة.")
    
    # استخدام موديل الـ Embedding المستقر
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    
    # تحميل الفيكتور ستور مع السماح بالتحميل المحلي
    vector_store = FAISS.load_local(
        vector_store_path, 
        embeddings, 
        allow_dangerous_deserialization=True
    )
    return vector_store

def get_rag_chain(vector_store_path: str = "vectorstore"):
    """
    بناء الـ RAG Chain باستخدام أحدث موديل Gemini متاح لتجنب أخطاء الـ 404.
    """
    # 1. تحميل البيانات من الـ Vector Store
    vector_store = load_vector_store(vector_store_path)
    retriever = vector_store.as_retriever(search_kwargs={"k": 5})

    # 2. إعداد الموديل (تم التعديل لـ gemini-1.5-flash-latest لضمان الاستقرار)
    llm = ChatGoogleGenerativeAI(
        model="gemini-3-flash-preview",
        temperature=0.2,
        convert_system_message_to_human=True
    )

    # 3. تعريف الـ Prompt الخاص بالمساعد الذكي
    system_prompt = (
        "You are a helpful assistant specialized in analyzing documents. "
        "Answer the question based ONLY on the following context. "
        "If the answer is not in the context, say 'I don't know based on the provided documents.'\n\n"
        "{context}"
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            ("human", "{input}"),
        ]
    )

    # 4. تجميع الـ Chain
    question_answer_chain = create_stuff_documents_chain(llm, prompt)
    rag_chain = create_retrieval_chain(retriever, question_answer_chain)

    return rag_chain