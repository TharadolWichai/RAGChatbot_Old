# main_astrapy.py - AstraDB Version using astrapy directly
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate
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

# ✅ สร้าง Custom Retriever สำหรับ AstraDB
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

# ✅ สร้าง Prompt (เหมือนเดิม)
PROMPT = PromptTemplate.from_template("""
บริบทต่อไปนี้คือข้อมูลเกี่ยวกับอาจารย์ในคณะวิทยาลัยการคอมพิวเตอร์ มหาวิทยาลัยขอนแก่น
คุณคือผู้ช่วยที่ให้ข้อมูลเกี่ยวกับอาจารย์ในคณะวิทยาลัยการคอมพิวเตอร์ มหาวิทยาลัยขอนแก่น 
หากไม่พบข้อมูลในฐานความรู้ ให้ตอบว่า "ขอโทษ ฉันไม่พบข้อมูลในระบบ"
---------------------
{context}
---------------------
คำถาม: {question}
ตอบโดยย่อที่สุด:
""")

# ✅ โหลด Chat Model - Fixed for OpenRouter
openrouter_api_key = os.getenv("OPENROUTER_API_KEY")

if not openrouter_api_key:
    print("⚠️ Warning: OPENROUTER_API_KEY not found in .env file")
    print("LLM responses will not work without API key")
    llm = None
else:
    try:
        llm = ChatOpenAI(
            model="microsoft/wizardlm-2-8x22b",  # Free model on OpenRouter
            temperature=0,
            openai_api_key=openrouter_api_key,
            openai_api_base="https://openrouter.ai/api/v1",
            default_headers={
                "HTTP-Referer": "https://github.com/your-repo",
                "X-Title": "Faculty RAG Chatbot"
            }
        )
        print("✅ OpenRouter LLM initialized successfully")
    except Exception as e:
        print(f"❌ Error initializing LLM: {e}")
        llm = None

# ✅ สร้าง Manual QA Function
def manual_qa_chain(question: str) -> str:
    """
    Manual QA chain ที่ควบคุมการทำงานได้ทุกขั้นตอน - AstraDB Version with astrapy
    """
    try:
        print(f"🔍 กำลังค้นหาข้อมูลสำหรับคำถาม: {question}")
        print("🌐 ใช้ AstraDB Cloud Vector Database (astrapy)")
        
        # ขั้นตอน 1: ดึงข้อมูลจาก retriever
        retrieved_docs = retriever.get_relevant_documents(question)
        
        if not retrieved_docs:
            return "ขอโทษ ฉันไม่พบข้อมูลในระบบ"
        
        print(f"📚 พบข้อมูล {len(retrieved_docs)} รายการจาก AstraDB")
        
        # ขั้นตอน 2: แสดงผลลัพธ์ทั้งหมดก่อน
        print("\n" + "="*60)
        print("📋 ผลการค้นหาทั้งหมดจาก AstraDB:")
        print("="*60)
        
        for i, doc in enumerate(retrieved_docs, 1):
            print(f"\n🔸 ผลลัพธ์ที่ {i}:")
            print("-" * 40)
            print(doc.page_content.strip())
            print("-" * 40)
        
        print("\n" + "="*60)
        
        # ขั้นตอน 3: เลือกจำนวนที่จะใช้ในการตอบ
        # กำหนดจำนวน context ตามความเหมาะสม
        if len(retrieved_docs) <= 3:
            max_context_items = len(retrieved_docs)  # ใช้ทั้งหมดถ้าน้อย
        elif len(retrieved_docs) <= 7:
            max_context_items = min(5, len(retrieved_docs))  # ใช้ 5 รายการ
        else:
            max_context_items = 3  # ใช้แค่ 3 รายการแรก ถ้ามีเยอะมาก
        
        selected_docs = retrieved_docs[:max_context_items]
        
        print(f"🎯 เลือกใช้ {len(selected_docs)} รายการแรก (จากทั้งหมด {len(retrieved_docs)} รายการ) สำหรับการตอบคำถาม")
        print(f"💡 เหตุผล: {'ใช้ทั้งหมด' if len(selected_docs) == len(retrieved_docs) else 'เลือกรายการที่เกี่ยวข้องมากที่สุด'}")
        print("="*60)
        
        # จัดเตรียม context สำหรับ LLM
        context_parts = []
        print("\n📝 CONTEXT สำหรับ LLM:")
        print("-" * 40)
        
        for i, doc in enumerate(selected_docs, 1):
            print(f"📄 Context {i}: {doc.page_content.strip()[:100]}...")
            context_parts.append(f"ข้อมูลที่ {i}:\n{doc.page_content}\n")
        
        context = "\n".join(context_parts)
        print("\n" + "="*60)
        
        # ขั้นตอน 3: สร้าง prompt
        formatted_prompt = PROMPT.format(
            context=context,
            question=question
        )
        
        print("💭 กำลังประมวลผลคำตอบ...")
        
        # ขั้นตอน 4: เรียกใช้ LLM
        if llm is None:
            return "⚠️ ไม่สามารถตอบคำถามได้ เนื่องจากไม่มี API key สำหรับ LLM"
        
        try:
            response = llm.invoke(formatted_prompt)  # Use invoke instead of predict
            return response.content.strip()
        except Exception as llm_error:
            print(f"❌ LLM Error: {llm_error}")
            # Return search results directly if LLM fails
            return f"พบข้อมูลที่เกี่ยวข้อง {len(retrieved_docs)} รายการ แต่ไม่สามารถประมวลผลคำตอบได้"
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        return "ขอโทษ เกิดข้อผิดพลาดในการประมวลผล กรุณาลองใหม่อีกครั้ง"

# ✅ เริ่มถาม
if __name__ == "__main__":
    print("🎓 ระบบถาม-ตอบ ข้อมูลคณะคอมพิวเตอร์ มข. (AstraDB Version with astrapy)")
    print("🌐 ใช้ AstraDB Cloud Vector Database")
    print("พิมพ์ 'exit' เพื่อออก\n")

    while True:
        question = input("❓ ถามมาเลย: ")
        if question.lower() == "exit":
            break

        # ใช้ manual QA chain แทน
        result = manual_qa_chain(question)
        print("🤖 คำตอบ:", result)
        print("-" * 50)
