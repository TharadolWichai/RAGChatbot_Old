# main_astradb.py - AstraDB Version
from langchain_astradb import AstraDBVectorStore
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.schema import BaseRetriever, Document
from langchain.callbacks.manager import CallbackManagerForRetrieverRun
import os
from dotenv import load_dotenv
from typing import List 
import cassio

load_dotenv()

# Initialize AstraDB connection
cassio.init(
    token=os.getenv("ASTRA_DB_APPLICATION_TOKEN"),
    database_id=os.getenv("ASTRA_DB_API_ENDPOINT").split("https://")[1].split("-")[0],  # Extract database ID from endpoint
    keyspace=os.getenv("ASTRA_DB_KEYSPACE", "default_keyspace")
)

# ✅ เตรียม embedding และ vectordb
embedding = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# Initialize AstraDB Vector Store
vectordb = AstraDBVectorStore(
    collection_name="faculty_embeddings",
    embedding=embedding,
    token=os.getenv("ASTRA_DB_APPLICATION_TOKEN"),
    api_endpoint=os.getenv("ASTRA_DB_API_ENDPOINT"),
    namespace=os.getenv("ASTRA_DB_KEYSPACE", "default_keyspace")
)

# ✅ สร้าง Custom Retriever ที่ค้นหาได้หลากหลายขึ้น
class MultiSearchRetriever(BaseRetriever):
    def __init__(self, vectordb):
        super().__init__()
        self._vectordb = vectordb  # ใช้ private attribute
    
    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> List[Document]:
        print(f"🔍 Debug: กำลังค้นหาด้วย query: '{query}'")
        
        # ถ้าต้องการข้อมูลทั้งหมด ให้ใช้วิธีพิเศษ
        if any(word in query.lower() for word in ["ทั้งหมด", "ทุกคน", "all", "15", "20", "30"]):
            print("🎯 ตรวจพบคำขอข้อมูลทั้งหมด - ใช้การค้นหาแบบครอบคลุม")
            return self._get_comprehensive_search()
        
        # ใช้ similarity search ของ AstraDB
        print("🔍 กำลังค้นหาด้วย AstraDB similarity search...")
        
        # ค้นหาแบบหลากหลาย
        keywords = self._extract_keywords(query)
        thai_variations = self._generate_thai_variations(query)
        
        all_search_terms = keywords + thai_variations + [query]
        all_search_terms = [term for term in all_search_terms if term]
        
        print(f"🔑 Search terms: {all_search_terms}")
        
        all_docs = []
        for search_term in all_search_terms:
            try:
                docs = self._vectordb.similarity_search(search_term, k=10)
                all_docs.extend(docs)
            except Exception as e:
                print(f"⚠️ Error searching for '{search_term}': {e}")
        
        # ลบซ้ำ
        unique_docs = []
        seen_content = set()
        
        for doc in all_docs:
            if doc.page_content not in seen_content:
                unique_docs.append(doc)
                seen_content.add(doc.page_content)
        
        print(f"📊 Total unique documents: {len(unique_docs)} รายการ")
        
        # ถ้าไม่เจออะไรเลย ลองค้นหาแบบกว้างๆ
        if not unique_docs:
            print("⚠️ ไม่พบข้อมูลที่ตรงกัน ลองค้นหาแบบกว้าง...")
            try:
                unique_docs = self._vectordb.similarity_search("อาจารย์", k=20)
            except Exception as e:
                print(f"❌ Error in broad search: {e}")
                return []
        
        return unique_docs
    
    def _get_comprehensive_search(self) -> List[Document]:
        """ค้นหาข้อมูลแบบครอบคลุมทั้งหมด"""
        print("🚀 เริ่มการค้นหาแบบครอบคลุม...")
        
        # ใช้คำค้นหาหลากหลายเพื่อครอบคลุมทุกข้อมูล
        broad_queries = [
            "อาจารย์", "หลักสูตร", "นักวิชาการ", "พนักงาน", 
            "เจ้าหน้าที่", "ตำแหน่ง", "คณะ", "วิทยาการคอมพิวเตอร์",
            "เทคโนโลยีสารสนเทศ", "ปัญญาประดิษฐ์", "ภูมิสารสนเทศ",
            "ความมั่นคงปลอดภัย", "@kku.ac.th", "043-009"
        ]
        
        all_docs = []
        for query in broad_queries:
            try:
                docs = self._vectordb.similarity_search(query, k=20)
                all_docs.extend(docs)
            except Exception as e:
                print(f"⚠️ Error searching for '{query}': {e}")
        
        # ลบซ้ำ
        unique_docs = []
        seen_content = set()
        
        for doc in all_docs:
            if doc.page_content not in seen_content:
                unique_docs.append(doc)
                seen_content.add(doc.page_content)
        
        print(f"🎯 พบข้อมูลครอบคลุม: {len(unique_docs)} รายการ")
        
        # ส่งคืนสูงสุด 30 รายการ
        return unique_docs[:30]
    
    def _extract_keywords(self, query: str) -> List[str]:
        """แยกคำหลักจากคำถาม"""
        keywords = []
        words = query.split()
        
        for word in words:
            if len(word) > 1:  # ลดเงื่อนไขให้หาได้มากขึ้น
                keywords.append(word)
        
        return keywords
    
    def _generate_thai_variations(self, query: str) -> List[str]:
        """สร้างรูปแบบการค้นหาที่หลากหลายสำหรับภาษาไทย"""
        variations = []
        
        # เพิ่ม query ต้นฉบับ
        variations.append(query)
        
        # ลบคำที่ไม่จำเป็น
        common_words = ["อาจารย์", "ข้อมูล", "ขอ", "หา", "ค้นหา", "บอก", "แสดง"]
        cleaned_query = query
        for word in common_words:
            cleaned_query = cleaned_query.replace(word, "").strip()
        
        if cleaned_query and cleaned_query != query:
            variations.append(cleaned_query)
        
        # แยกคำและสร้างรูปแบบต่างๆ
        words = query.split()
        if len(words) > 1:
            # เอาแค่คำสำคัญ (ข้ามคำที่ไม่จำเป็น)
            important_words = [w for w in words if w not in common_words and len(w) > 1]
            if important_words:
                variations.append(" ".join(important_words))
        
        return list(set(variations))  # ลบซ้ำ

retriever = MultiSearchRetriever(vectordb)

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

# ✅ โหลด Chat Model (เหมือนเดิม)
llm = ChatOpenAI(
    model_name="openai/chatgpt-4o-latest",
    temperature=0,
    openai_api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
)

# ✅ สร้าง Manual QA Function
def manual_qa_chain(question: str) -> str:
    """
    Manual QA chain ที่ควบคุมการทำงานได้ทุกขั้นตอน - AstraDB Version
    """
    try:
        print(f"🔍 กำลังค้นหาข้อมูลสำหรับคำถาม: {question}")
        print("🌐 ใช้ AstraDB Cloud Vector Database")
        
        # ขั้นตอน 1: ดึงข้อมูลจาก retriever
        retrieved_docs = retriever.get_relevant_documents(question)
        
        if not retrieved_docs:
            return "ขอโทษ ฉันไม่พบข้อมูลในระบบ"
        
        print(f"📚 พบข้อมูล {len(retrieved_docs)} รายการจาก AstraDB")
        
        # ขั้นตอน 2: จัดเตรียม context และแสดง log
        context_parts = []
        print("\n" + "="*50)
        print("📋 CONTEXT ที่ดึงมาจาก AstraDB:")
        print("="*50)
        
        for i, doc in enumerate(retrieved_docs, 1):
            print(f"\n🔸 ข้อมูลที่ {i}:")
            print("-" * 30)
            print(doc.page_content.strip())
            print("-" * 30)
            context_parts.append(f"ข้อมูลที่ {i}:\n{doc.page_content}\n")
        
        context = "\n".join(context_parts)
        print("\n" + "="*50)
        
        # ขั้นตอน 3: สร้าง prompt
        formatted_prompt = PROMPT.format(
            context=context,
            question=question
        )
        
        print("💭 กำลังประมวลผลคำตอบ...")
        
        # ขั้นตอน 4: เรียกใช้ LLM
        response = llm.predict(formatted_prompt)
        
        return response.strip()
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        return "ขอโทษ เกิดข้อผิดพลาดในการประมวลผล กรุณาลองใหม่อีกครั้ง"

# ✅ เริ่มถาม
if __name__ == "__main__":
    print("🎓 ระบบถาม-ตอบ ข้อมูลคณะคอมพิวเตอร์ มข. (AstraDB Version)")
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
