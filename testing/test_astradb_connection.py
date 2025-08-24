from dotenv import load_dotenv
import os
from astrapy import DataAPIClient

load_dotenv()

def test_connection():
    print("🧪 Testing AstraDB connection...")
    
    # Check environment variables
    token = os.getenv("ASTRA_DB_APPLICATION_TOKEN")
    api_endpoint = os.getenv("ASTRA_DB_API_ENDPOINT")
    keyspace = os.getenv("ASTRA_DB_KEYSPACE", "default_keyspace")
    
    print(f"🔑 Token: {'✅ Found' if token else '❌ Missing'}")
    print(f"🌐 Endpoint: {'✅ Found' if api_endpoint else '❌ Missing'}")
    print(f"🏠 Keyspace: {keyspace}")
    
    if not token or not api_endpoint:
        print("\n❌ Missing credentials in .env file!")
        print("Please add:")
        print("ASTRA_DB_APPLICATION_TOKEN=your_token_here")
        print("ASTRA_DB_API_ENDPOINT=your_endpoint_here")
        return False
    
    try:
        # Test connection
        client = DataAPIClient(token=token)
        database = client.get_database_by_api_endpoint(api_endpoint)
        
        # Test database access
        collections = list(database.list_collection_names())
        print(f"✅ Connected successfully!")
        print(f"📂 Collections found: {collections}")
        
        return True
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

if __name__ == "__main__":
    success = test_connection()
    if success:
        print("\n🎉 Ready to proceed with data ingestion!")
    else:
        print("\n🔧 Please fix the connection issues first.")
