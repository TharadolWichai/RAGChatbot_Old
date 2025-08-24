"""
Migration script to transfer data from local Chroma to AstraDB
"""

import os
from dotenv import load_dotenv
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_astradb import AstraDBVectorStore
import cassio

load_dotenv()

def migrate_data():
    """Migrate data from local Chroma to AstraDB"""
    
    print("🔄 Starting migration from Local Chroma to AstraDB...")
    
    # Initialize embeddings
    embedding = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    
    # Load local Chroma database
    print("📂 Loading local Chroma database...")
    try:
        local_vectordb = Chroma(persist_directory="embeddings", embedding_function=embedding)
        all_data = local_vectordb.get()
        
        if not all_data['documents']:
            print("❌ No data found in local Chroma database!")
            return False
            
        print(f"📊 Found {len(all_data['documents'])} documents in local database")
        
    except Exception as e:
        print(f"❌ Error loading local Chroma: {e}")
        return False
    
    # Initialize AstraDB connection
    print("🌐 Connecting to AstraDB...")
    try:
        cassio.init(
            token=os.getenv("ASTRA_DB_APPLICATION_TOKEN"),
            database_id=os.getenv("ASTRA_DB_API_ENDPOINT").split("https://")[1].split("-")[0],
            keyspace=os.getenv("ASTRA_DB_KEYSPACE", "default_keyspace")
        )
        
        # Create AstraDB vector store
        astra_vectordb = AstraDBVectorStore(
            collection_name="faculty_embeddings",
            embedding=embedding,
            token=os.getenv("ASTRA_DB_APPLICATION_TOKEN"),
            api_endpoint=os.getenv("ASTRA_DB_API_ENDPOINT"),
            namespace=os.getenv("ASTRA_DB_KEYSPACE", "default_keyspace")
        )
        
    except Exception as e:
        print(f"❌ Error connecting to AstraDB: {e}")
        print("💡 Please check your AstraDB credentials in .env file")
        return False
    
    # Migrate documents
    print("📤 Migrating documents to AstraDB...")
    try:
        # Convert documents to LangChain Document format
        from langchain.schema import Document
        documents = []
        
        for i, doc_content in enumerate(all_data['documents']):
            # Get metadata if available
            metadata = {}
            if all_data.get('metadatas') and i < len(all_data['metadatas']):
                metadata = all_data['metadatas'][i] or {}
            
            documents.append(Document(
                page_content=doc_content,
                metadata=metadata
            ))
        
        # Add documents to AstraDB
        astra_vectordb.add_documents(documents)
        
        print(f"✅ Successfully migrated {len(documents)} documents to AstraDB!")
        
        # Verify migration
        print("🔍 Verifying migration...")
        test_results = astra_vectordb.similarity_search("อาจารย์", k=3)
        print(f"📋 Test search returned {len(test_results)} results")
        
        if test_results:
            print("✅ Migration verification successful!")
            print("\n🎉 Migration completed successfully!")
            print("💡 You can now use the AstraDB version of your application:")
            print("   - python main_astradb.py")
            print("   - python app_astradb.py")
            return True
        else:
            print("⚠️ Migration completed but verification failed")
            return False
            
    except Exception as e:
        print(f"❌ Error during migration: {e}")
        return False

def check_credentials():
    """Check if AstraDB credentials are properly configured"""
    
    print("🔑 Checking AstraDB credentials...")
    
    required_vars = [
        "ASTRA_DB_APPLICATION_TOKEN",
        "ASTRA_DB_API_ENDPOINT", 
        "ASTRA_DB_KEYSPACE"
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\n💡 Please add these to your .env file")
        print("📖 See ASTRADB_MIGRATION_GUIDE.md for details")
        return False
    
    print("✅ All required credentials found!")
    return True

if __name__ == "__main__":
    print("🚀 AstraDB Migration Tool")
    print("=" * 50)
    
    # Check credentials first
    if not check_credentials():
        exit(1)
    
    # Confirm migration
    print("\n⚠️  This will migrate data from local Chroma to AstraDB")
    print("📝 Make sure you have:")
    print("   1. Created AstraDB account and database")
    print("   2. Added credentials to .env file") 
    print("   3. Installed required packages (cassio, langchain-astradb)")
    
    confirm = input("\n❓ Continue with migration? (y/N): ")
    
    if confirm.lower() in ['y', 'yes']:
        success = migrate_data()
        if success:
            print("\n🎯 Migration completed successfully!")
            print("🗂️  Your local Chroma database is still intact as backup")
        else:
            print("\n❌ Migration failed. Please check the errors above.")
            exit(1)
    else:
        print("❌ Migration cancelled by user")
        exit(0)
