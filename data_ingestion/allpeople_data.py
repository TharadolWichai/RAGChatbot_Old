import requests
import json
from dotenv import load_dotenv
import os
from langchain.schema import Document
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from astrapy import DataAPIClient
import uuid

load_dotenv()

def main():
    print("🚀 Starting AstraDB ingestion with astrapy...")
    
    # Check environment variables
    token = os.getenv("ASTRA_DB_APPLICATION_TOKEN")
    api_endpoint = os.getenv("ASTRA_DB_API_ENDPOINT")
    keyspace = os.getenv("ASTRA_DB_KEYSPACE", "default_keyspace")
    
    if not token or not api_endpoint:
        print("❌ Error: Missing AstraDB credentials in .env file")
        print("Please add:")
        print("ASTRA_DB_APPLICATION_TOKEN=your_token_here")
        print("ASTRA_DB_API_ENDPOINT=your_endpoint_here")
        return False
    
    print(f"🔑 Using endpoint: {api_endpoint}")
    print(f"🏠 Using keyspace: {keyspace}")
    
    # Initialize AstraDB client
    try:
        client = DataAPIClient(token=token)
        database = client.get_database_by_api_endpoint(api_endpoint)
        print("✅ Connected to AstraDB successfully!")
    except Exception as e:
        print(f"❌ Failed to connect to AstraDB: {e}")
        return False
    
    # Get existing collection (should be created via AstraDB UI with vector support)
    collection_name = "faculty_embeddings"
    try:
        # List existing collections first
        existing_collections = list(database.list_collection_names())
        print(f"📂 Existing collections: {existing_collections}")
        
        if collection_name in existing_collections:
            collection = database.get_collection(collection_name)
            print(f"📂 Using existing collection: {collection_name}")
        else:
            print(f"❌ Collection {collection_name} not found!")
            print("Please create the collection via AstraDB UI with vector support:")
            print("  - Collection Name: faculty_embeddings")
            print("  - Vector Dimension: 384")
            print("  - Vector Metric: cosine")
            return False
            
    except Exception as e:
        print(f"❌ Failed to access collection: {e}")
        return False
    
    # Fetch data from API (same as original)
    print("🌐 Fetching faculty data from API...")
    try:
        url = "https://api.computing.kku.ac.th/api/v1/user/getUserByClassIds/?classId=[1,+2,+3]"
        res = requests.get(url)
        data = res.json()
        users_raw = data["data"]["items"]
        print(f"📊 Retrieved {len(users_raw)} faculty records")
    except Exception as e:
        print(f"❌ Failed to fetch data from API: {e}")
        return False
    
    # Process data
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
        position = (item.get("academicPosition") or "").strip()
        email = (item.get("email") or "").strip()
        tel = (item.get("telephone") or "").strip()

        if firstname:
            content = f"""ชื่อ: {firstname} {lastname}
ตำแหน่ง: {position}
อีเมล: {email}
เบอร์โทร: {tel}
"""
            docs.append(Document(page_content=content))
            print(f"✅ Processed: {firstname} {lastname}")

    if len(docs) == 0:
        print("🚨 No data found for vector creation")
        return False

    print(f"📝 Processed {len(docs)} documents")

    # Split documents
    splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(docs)
    print(f"📄 Created {len(chunks)} chunks")

    # Initialize embeddings
    print("🧠 Initializing embeddings model...")
    embedding = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

    # Generate embeddings and insert to AstraDB
    print("💾 Inserting data into AstraDB...")
    
    documents_to_insert = []
    for i, chunk in enumerate(chunks):
        # Generate embedding
        vector = embedding.embed_query(chunk.page_content)
        
        # Prepare document for insertion
        doc = {
            "_id": str(uuid.uuid4()),
            "content": chunk.page_content,
            "$vector": vector,
            "metadata": chunk.metadata
        }
        documents_to_insert.append(doc)
        
        if i % 10 == 0:
            print(f"📊 Processed {i+1}/{len(chunks)} chunks...")
    
    # Insert all documents
    try:
        result = collection.insert_many(documents_to_insert)
        print(f"✅ Successfully inserted {len(result.inserted_ids)} documents into AstraDB!")
    except Exception as e:
        print(f"❌ Failed to insert documents: {e}")
        return False
    
    # Verify insertion
    try:
        count = collection.count_documents({})
        print(f"🔍 Total documents in collection: {count}")
    except Exception as e:
        print(f"⚠️ Could not verify document count: {e}")
    
    print("🎉 AstraDB ingestion completed successfully!")
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        exit(1)
