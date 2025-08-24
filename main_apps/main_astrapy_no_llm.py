# main_astrapy_no_llm.py - AstraDB Version without LLM (Direct search results)
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.schema import BaseRetriever, Document
from langchain.callbacks.manager import CallbackManagerForRetrieverRun
import os
from dotenv import load_dotenv
from typing import List 
from astrapy import DataAPIClient

load_dotenv()

# ✅ เตรียม embedding
embedding = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# Initialize AstraDB client
token = os.getenv("ASTRA_DB_APPLICATION_TOKEN")
api_endpoint = os.getenv("ASTRA_DB_API_ENDPOINT")
keyspace = os.getenv("ASTRA_DB_KEYSPACE", "default_keyspace")

if not token or not api_endpoint:
    print("❌ Error: Missing AstraDB credentials in .env file")
    exit(1)

client = DataAPIClient(token=token)
database = client.get_database_by_api_endpoint(api_endpoint)
collection = database.get_collection("faculty_embeddings")

# ✅ สร้าง Custom Retriever สำหรับ AstraDB (same as before)
class AstraPyRetriever(BaseRetriever):
    def __init__(self, collection, embedding):
        super().__init__()
        self._collection = collection
        self._embedding = embedding
    
    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> List[Document]:
        print(f"🔍 Debug: กำลังค้นหาด้วย query: '{query}'")
        
        # ถ้าต้องการข้อมูลทั้งหมด ให้ใช้วิธีพิเศษ
        if any(word in query.lower() for word in ["ทั้งหมด", "ทุกคน", "all", "15", "20", "30"]):
            print("🎯 ตรวจพบคำขอข้อมูลทั้งหมด - ใช้การค้นหาแบบครอบคลุม")
            return self._get_comprehensive_search()
        
        # Try multiple search strategies
        print("🔍 กำลังค้นหาด้วย AstraDB hybrid search...")
        
        # Strategy 1: Text search first for exact name matches
        text_results = self._text_search(query)
        
        # Strategy 2: Vector search
        vector_results = self._vector_search(query)
        
        # Combine results, prioritizing text search for exact matches
        all_documents = []
        seen_content = set()
        
        # Add text search results first (higher priority)
        for doc in text_results:
            if doc.page_content not in seen_content:
                all_documents.append(doc)
                seen_content.add(doc.page_content)
        
        # Add vector search results
        for doc in vector_results:
            if doc.page_content not in seen_content:
                all_documents.append(doc)
                seen_content.add(doc.page_content)
        
        print(f"📊 Found {len(text_results)} from text search, {len(vector_results)} from vector search")
        print(f"📊 Total unique results: {len(all_documents)}")
        
        return all_documents[:10]  # Return top 10 results
    
    def _get_comprehensive_search(self) -> List[Document]:
        """ค้นหาข้อมูลแบบครอบคลุมทั้งหมด"""
        print("🚀 เริ่มการค้นหาแบบครอบคลุม...")
        
        try:
            # Get all documents
            results = self._collection.find({}, limit=50)
            
            documents = []
            for result in results:
                doc = Document(
                    page_content=result.get("content", ""),
                    metadata=result.get("metadata", {})
                )
                documents.append(doc)
            
            print(f"🎯 พบข้อมูลครอบคลุม: {len(documents)} รายการ")
            return documents[:30]  # ส่งคืนสูงสุด 30 รายการ
            
        except Exception as e:
            print(f"❌ Error in comprehensive search: {e}")
            return []
    
    def _vector_search(self, query: str) -> List[Document]:
        """ค้นหาแบบ vector search"""
        try:
            # Generate query embedding
            query_vector = self._embedding.embed_query(query)
            
            # Perform vector search
            results = self._collection.find(
                {},
                sort={"$vector": query_vector},
                limit=10
            )
            
            documents = []
            for result in results:
                doc = Document(
                    page_content=result.get("content", ""),
                    metadata=result.get("metadata", {})
                )
                documents.append(doc)
            
            return documents
            
        except Exception as e:
            print(f"❌ Error in vector search: {e}")
            return []

    def _text_search(self, query: str) -> List[Document]:
        """ค้นหาแบบ text search สำหรับชื่อที่แม่นยำ - ใช้ all documents แล้วกรองใน Python"""
        try:
            # Get all documents and filter in Python (since AstraDB doesn't support $regex)
            results = self._collection.find({}, limit=100)
            
            # Extract keywords from query
            keywords = self._extract_search_keywords(query)
            documents = []
            
            for result in results:
                content = result.get("content", "").lower()
                
                # Check if any keyword matches
                for keyword in keywords:
                    if keyword.lower() in content:
                        doc = Document(
                            page_content=result.get("content", ""),
                            metadata=result.get("metadata", {})
                        )
                        # Avoid duplicates
                        if not any(d.page_content == doc.page_content for d in documents):
                            documents.append(doc)
                        break  # Found a match, no need to check other keywords
            
            print(f"📝 Text search found {len(documents)} documents")
            return documents[:10]  # Return top 10
            
        except Exception as e:
            print(f"❌ Error in text search: {e}")
            return []
    
    def _extract_search_keywords(self, query: str) -> List[str]:
        """แยกคำสำคัญจากคำค้นหา"""
        # Remove common words
        stop_words = ["ขอ", "ข้อมูล", "อาจารย์", "หา", "ค้นหา", "บอก", "แสดง", "ใคร", "คือ"]
        
        keywords = []
        words = query.split()
        
        for word in words:
            if word not in stop_words and len(word) > 1:
                keywords.append(word)
        
        # Also add the original query
        if query not in keywords:
            keywords.append(query)
            
        return keywords

retriever = AstraPyRetriever(collection, embedding)

# ✅ สร้าง Simple QA Function (ไม่ใช้ LLM)
def simple_qa_chain(question: str) -> str:
    """
    Simple QA chain ที่ส่งคืนผลลัพธ์การค้นหาโดยตรง (ไม่ใช้ LLM)
    """
    try:
        print(f"🔍 กำลังค้นหาข้อมูลสำหรับคำถาม: {question}")
        print("🌐 ใช้ AstraDB Cloud Vector Database (No LLM)")
        
        # ดึงข้อมูลจาก retriever
        retrieved_docs = retriever.get_relevant_documents(question)
        
        if not retrieved_docs:
            return "ขอโทษ ฉันไม่พบข้อมูลในระบบ"
        
        print(f"📚 พบข้อมูล {len(retrieved_docs)} รายการจาก AstraDB")
        
        # แสดงผลลัพธ์การค้นหาโดยตรง
        result_parts = []
        result_parts.append(f"🎯 พบข้อมูลที่เกี่ยวข้อง {len(retrieved_docs)} รายการ:\n")
        
        for i, doc in enumerate(retrieved_docs, 1):
            content = doc.page_content.strip()
            result_parts.append(f"📋 ผลลัพธ์ที่ {i}:")
            result_parts.append(content)
            result_parts.append("-" * 40)
        
        return "\n".join(result_parts)
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        return "ขอโทษ เกิดข้อผิดพลาดในการประมวลผล กรุณาลองใหม่อีกครั้ง"

# ✅ เริ่มถาม
if __name__ == "__main__":
    print("🎓 ระบบค้นหาข้อมูลคณะคอมพิวเตอร์ มข. (AstraDB Version - No LLM)")
    print("🌐 ใช้ AstraDB Cloud Vector Database")
    print("💡 ระบบนี้แสดงผลลัพธ์การค้นหาโดยตรง (ไม่ใช้ AI ตอบคำถาม)")
    print("พิมพ์ 'exit' เพื่อออก\n")

    while True:
        question = input("❓ ค้นหาข้อมูล: ")
        if question.lower() == "exit":
            break

        result = simple_qa_chain(question)
        print("🔍 ผลการค้นหา:")
        print(result)
        print("=" * 60)
