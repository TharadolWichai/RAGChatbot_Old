from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

# Load embeddings (same as main.py)
embedding = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# Load the vector database from the specified directory
vectordb = Chroma(persist_directory="embeddings", embedding_function=embedding)

# Retrieve all vectors from the database
all_data = vectordb.get()

print(f"จำนวนข้อมูลทั้งหมดในฐาน: {len(all_data['documents'])} รายการ")
print("="*60)

# Print each document
for i, doc in enumerate(all_data['documents'], 1):
    print(f"\nข้อมูลที่ {i}:")
    print("-" * 40)
    print(doc)
    print("-" * 40)