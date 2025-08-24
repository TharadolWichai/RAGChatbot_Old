import requests
import json
from dotenv import load_dotenv
import os
from langchain.schema import Document
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_astradb import AstraDBVectorStore
import cassio

load_dotenv()

# Initialize AstraDB connection
cassio.init(
    token=os.getenv("ASTRA_DB_APPLICATION_TOKEN"),
    database_id=os.getenv("ASTRA_DB_API_ENDPOINT").split("https://")[1].split("-")[0],  # Extract database ID from endpoint
    keyspace=os.getenv("ASTRA_DB_KEYSPACE", "default_keyspace")
)

# Fetch data from API (same as original)
url = "https://api.computing.kku.ac.th/api/v1/user/getUserByClassIds/?classId=[1,+2,+3]"
res = requests.get(url)
data = res.json()

users_raw = data["data"]["items"]

docs = []
for item in users_raw:
    raw_localized = item.get("userLocalized", [])
    if isinstance(raw_localized, str):
        try:
            localized_list = json.loads(raw_localized)
        except json.JSONDecodeError:
            localized_list = []
    else:
        localized_list = raw_localized

    localized = next((u for u in localized_list if u.get("languageId") == 1), {})

    firstname = (localized.get("firstname") or "").strip()
    lastname = (localized.get("lastname") or "").strip()
    print(f"ชื่อ: {firstname} {lastname}")
    position = (item.get("academicPosition") or "").strip()
    print(f"ตำแหน่ง: {position}")
    email = (item.get("email") or "").strip()
    print(f"อีเมล: {email}")
    tel = (item.get("telephone") or "").strip()
    print(f"เบอร์โทร: {tel}")

    if firstname:
        content = f"""ชื่อ: {firstname} {lastname}
ตำแหน่ง: {position}
อีเมล: {email}
เบอร์โทร: {tel}
"""
        docs.append(Document(page_content=content))

if len(docs) == 0:
    print("🚨 ไม่พบข้อมูลสำหรับสร้างเวกเตอร์เลย")
    exit()

# Split documents
splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents(docs)

# Initialize embeddings (same as original)
embedding = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# Create AstraDB vector store
print("🚀 กำลังสร้าง AstraDB Vector Store...")
vectordb = AstraDBVectorStore(
    collection_name="faculty_embeddings",
    embedding=embedding,
    token=os.getenv("ASTRA_DB_APPLICATION_TOKEN"),
    api_endpoint=os.getenv("ASTRA_DB_API_ENDPOINT"),
    namespace=os.getenv("ASTRA_DB_KEYSPACE", "default_keyspace")
)

# Add documents to AstraDB
print("📊 กำลังเพิ่มข้อมูลลงใน AstraDB...")
vectordb.add_documents(chunks)

print(f"✅ สร้าง AstraDB Vector Store สำเร็จ! ทั้งหมด {len(chunks)} chunk 🎉")
print("🌐 ข้อมูลถูกเก็บไว้ใน AstraDB cloud database แล้ว!")
