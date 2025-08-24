from dotenv import load_dotenv
import os
from astrapy import DataAPIClient

load_dotenv()

def delete_collection():
    print("🗑️ Deleting existing collection...")
    
    # Connect to AstraDB
    token = os.getenv("ASTRA_DB_APPLICATION_TOKEN")
    api_endpoint = os.getenv("ASTRA_DB_API_ENDPOINT")
    
    client = DataAPIClient(token=token)
    database = client.get_database_by_api_endpoint(api_endpoint)
    
    try:
        # List collections
        collections = list(database.list_collection_names())
        print(f"📂 Existing collections: {collections}")
        
        if "faculty_embeddings" in collections:
            database.drop_collection("faculty_embeddings")
            print("✅ Deleted faculty_embeddings collection")
        else:
            print("ℹ️ No faculty_embeddings collection to delete")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    delete_collection()
