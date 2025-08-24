import requests
import json
from dotenv import load_dotenv
import os
from langchain.schema import Document
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.embeddings import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

load_dotenv()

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

splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents(docs)

embedding = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
vectordb = Chroma.from_documents(chunks, embedding, persist_directory="embeddings")
vectordb.persist()

print(f"✅ สร้างเวกเตอร์สำเร็จ! ทั้งหมด {len(chunks)} chunk 🎉")
