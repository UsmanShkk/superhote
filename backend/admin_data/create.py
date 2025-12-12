from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PayloadSchemaType
import os
from dotenv import load_dotenv

load_dotenv()

print("🔍 Checking environment variables...")
print(f"Qdrant URL: {os.getenv('Qdrant_URL')}")
print(f"Qdrant API Key: {'Found' if os.getenv('Qdrant_API_KEY') else 'Not Found'}")

try:
    qdrant_client = QdrantClient(
        url=os.getenv('Qdrant_URL'),
        api_key=os.getenv('Qdrant_API_KEY')
    )
    print("✅ Connected to Qdrant")
    
    # Check if collection exists
    collections = qdrant_client.get_collections().collections
    collection_names = [col.name for col in collections]
    print(f"📋 Existing collections: {collection_names}")
    
    if "airbnb" in collection_names:
        print("⚠️ Collection 'airbnb' already exists!")
    else:
        # Create collection
        print("📦 Creating collection 'airbnb'...")
        qdrant_client.create_collection(
            collection_name="airbnb",
            vectors_config=VectorParams(
                size=1536,
                distance=Distance.COSINE
            )
        )
        print("✅ Collection created!")
        
        # Create index
        print("🔧 Creating index...")
        qdrant_client.create_payload_index(
            collection_name="airbnb",
            field_name="metadata.property_id",
            field_schema=PayloadSchemaType.KEYWORD
        )
        print("✅ Index created!")
        
    print("✅ Setup complete!")
    
except Exception as e:
    print(f"❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()