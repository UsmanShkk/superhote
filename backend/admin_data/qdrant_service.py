# import os
# from typing import List, Dict
# from langchain_openai import OpenAIEmbeddings, ChatOpenAI
# from langchain_qdrant import QdrantVectorStore
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_core.documents import Document
# from qdrant_client import QdrantClient
# from qdrant_client.models import Distance, VectorParams, Filter, FieldCondition, MatchValue, PayloadSchemaType
# from datetime import datetime
# import hashlib
# import json

# # Initialize clients
# openai_embeddings = OpenAIEmbeddings(
#     model="text-embedding-3-small",
#     openai_api_key=os.getenv('OPENAI_API_KEY')
# )

# qdrant_client = QdrantClient(
#     url=os.getenv('Qdrant_URL'),
#     api_key=os.getenv('Qdrant_API_KEY')
# )

# llm = ChatOpenAI(
#     model="gpt-4o-mini",
#     temperature=0.7,
#     openai_api_key=os.getenv('OPENAI_API_KEY')
# )

# COLLECTION_NAME = "airbnb"
# EMBEDDING_DIMENSION = 1536


# def initialize_collection():
#     """Create Qdrant collection if it doesn't exist"""
#     try:
#         collections = qdrant_client.get_collections().collections
#         collection_names = [col.name for col in collections]
        
#         if COLLECTION_NAME not in collection_names:
#             from qdrant_client.models import PayloadSchemaType
            
#             # Create collection
#             qdrant_client.create_collection(
#                 collection_name=COLLECTION_NAME,
#                 vectors_config=VectorParams(
#                     size=EMBEDDING_DIMENSION,
#                     distance=Distance.COSINE
#                 )
#             )
#             print(f"✅ Created collection: {COLLECTION_NAME}")
            
#             # Create payload index for property_id filtering
#             qdrant_client.create_payload_index(
#                 collection_name=COLLECTION_NAME,
#                 field_name="metadata.property_id",
#                 field_schema=PayloadSchemaType.KEYWORD
#             )
#             print(f"✅ Created index on metadata.property_id")
#         else:
#             print(f"✅ Collection already exists: {COLLECTION_NAME}")
            
#             # Ensure index exists even if collection already exists
#             try:
#                 from qdrant_client.models import PayloadSchemaType
#                 qdrant_client.create_payload_index(
#                     collection_name=COLLECTION_NAME,
#                     field_name="metadata.property_id",
#                     field_schema=PayloadSchemaType.KEYWORD
#                 )
#                 print(f"✅ Created/verified index on metadata.property_id")
#             except Exception as e:
#                 # Index might already exist
#                 print(f"ℹ️ Index might already exist: {str(e)}")
            
#     except Exception as e:
#         print(f"❌ Error initializing collection: {str(e)}")
#         raise


# def create_documents_from_knowledge(knowledge_obj) -> List[Document]:
#     """
#     Create LangChain Documents from PropertyKnowledge object
#     Each category becomes a separate document with metadata
#     """
#     documents = []
#     property_id = str(knowledge_obj.property.id)
#     property_name = knowledge_obj.property.name
    
#     # Helper function to create document
#     def add_document(category: str, text_parts: List[str]):
#         text_parts = [part for part in text_parts if part and part.strip()]
#         if text_parts:
#             content = " ".join(text_parts)
#             doc = Document(
#                 page_content=content,
#                 metadata={
#                     "property_id": property_id,
#                     "property_name": property_name,
#                     "category": category,
#                     "updated_at": datetime.now().isoformat()
#                 }
#             )
#             documents.append(doc)
    
#     # 1. Check-in document
#     check_in_parts = []
#     if knowledge_obj.check_in_time:
#         check_in_parts.append(f"Check-in time is {knowledge_obj.check_in_time}.")
#     if knowledge_obj.check_in_instructions:
#         check_in_parts.append(knowledge_obj.check_in_instructions)
#     if knowledge_obj.door_code_info:
#         check_in_parts.append(f"Door access: {knowledge_obj.door_code_info}")
#     add_document("check_in", check_in_parts)
    
#     # 2. Check-out document
#     check_out_parts = []
#     if knowledge_obj.check_out_time:
#         check_out_parts.append(f"Check-out time is {knowledge_obj.check_out_time}.")
#     if knowledge_obj.check_out_instructions:
#         check_out_parts.append(knowledge_obj.check_out_instructions)
#     add_document("check_out", check_out_parts)
    
#     # 3. WiFi document
#     wifi_parts = []
#     if knowledge_obj.wifi_ssid:
#         wifi_parts.append(f"WiFi network name (SSID) is {knowledge_obj.wifi_ssid}.")
#     if knowledge_obj.wifi_password:
#         wifi_parts.append(f"WiFi password is {knowledge_obj.wifi_password}.")
#     if knowledge_obj.wifi_troubleshooting:
#         wifi_parts.append(f"Troubleshooting: {knowledge_obj.wifi_troubleshooting}")
#     add_document("wifi", wifi_parts)
    
#     # 4. Parking document
#     if knowledge_obj.parking_instructions:
#         add_document("parking", [knowledge_obj.parking_instructions])
    
#     # 5. House rules document
#     if knowledge_obj.house_rules:
#         add_document("house_rules", [knowledge_obj.house_rules])
    
#     # 6. Cleaning document
#     cleaning_parts = []
#     if knowledge_obj.cleaning_schedule:
#         cleaning_parts.append(f"Cleaning schedule: {knowledge_obj.cleaning_schedule}")
#     if knowledge_obj.extra_cleaning_request:
#         cleaning_parts.append(f"Extra cleaning request process: {knowledge_obj.extra_cleaning_request}")
#     add_document("cleaning", cleaning_parts)
    
#     # 7. Trash document
#     if knowledge_obj.trash_instructions:
#         add_document("trash", [knowledge_obj.trash_instructions])
    
#     # 8. Emergency document
#     emergency_parts = []
#     if knowledge_obj.property_address:
#         emergency_parts.append(f"Property address: {knowledge_obj.property_address}")
#     if knowledge_obj.emergency_contacts:
#         contacts_list = []
#         for contact in knowledge_obj.emergency_contacts:
#             name = contact.get('name', '')
#             phone = contact.get('phone', '')
#             role = contact.get('role', '')
#             if name and phone:
#                 contact_str = f"{name} ({role}): {phone}" if role else f"{name}: {phone}"
#                 contacts_list.append(contact_str)
#         if contacts_list:
#             emergency_parts.append("Emergency contacts: " + ", ".join(contacts_list))
#     add_document("emergency", emergency_parts)
    
#     # 9. Appliances document
#     if knowledge_obj.appliance_instructions:
#         add_document("appliances", [knowledge_obj.appliance_instructions])
    
#     return documents


# def calculate_content_hash(knowledge_obj) -> str:
#     """Calculate MD5 hash of knowledge content to detect changes"""
#     content = {
#         'check_in_instructions': knowledge_obj.check_in_instructions,
#         'check_in_time': knowledge_obj.check_in_time,
#         'door_code_info': knowledge_obj.door_code_info,
#         'check_out_instructions': knowledge_obj.check_out_instructions,
#         'check_out_time': knowledge_obj.check_out_time,
#         'wifi_ssid': knowledge_obj.wifi_ssid,
#         'wifi_password': knowledge_obj.wifi_password,
#         'wifi_troubleshooting': knowledge_obj.wifi_troubleshooting,
#         'parking_instructions': knowledge_obj.parking_instructions,
#         'house_rules': knowledge_obj.house_rules,
#         'cleaning_schedule': knowledge_obj.cleaning_schedule,
#         'extra_cleaning_request': knowledge_obj.extra_cleaning_request,
#         'trash_instructions': knowledge_obj.trash_instructions,
#         'emergency_contacts': knowledge_obj.emergency_contacts,
#         'property_address': knowledge_obj.property_address,
#         'appliance_instructions': knowledge_obj.appliance_instructions,
#     }
#     content_str = json.dumps(content, sort_keys=True, default=str)
#     return hashlib.md5(content_str.encode()).hexdigest()


# def sync_property_to_qdrant(knowledge_obj):
#     """
#     Sync property knowledge to Qdrant using LangChain
#     Only syncs if content has changed (using hash comparison)
#     """
#     property_id = str(knowledge_obj.property.id)
#     print(f"🔄 Starting sync for property {property_id}")
    
#     try:
#         # Calculate current content hash
#         current_hash = calculate_content_hash(knowledge_obj)
        
#         # Check if content has changed
#         if knowledge_obj.content_hash == current_hash:
#             print(f"⏭️ Content unchanged for property {property_id}, skipping sync")
#             return
        
#         print(f"📝 Content changed, syncing to Qdrant...")
        
#         # Step 1: Delete old documents for this property
#         print(f"🗑️ Deleting old documents for property {property_id}")
#         delete_property_from_qdrant(property_id)
        
#         # Step 2: Create documents
#         print(f"📝 Creating documents for property {property_id}")
#         documents = create_documents_from_knowledge(knowledge_obj)
        
#         if not documents:
#             print(f"⚠️ No documents created for property {property_id} - no data to sync")
#             return
        
#         print(f"📦 Created {len(documents)} documents")
        
#         # Step 3: Create vector store and add documents
#         print(f"🔗 Connecting to Qdrant and adding documents...")
#         vector_store = QdrantVectorStore(
#             client=qdrant_client,
#             collection_name=COLLECTION_NAME,
#             embedding=openai_embeddings
#         )
        
#         # Add documents to Qdrant
#         print(f"⬆️ Uploading to Qdrant...")
#         ids = vector_store.add_documents(documents)
#         print(f"✅ Added documents with IDs: {ids}")
        
#         # Update hash and last_synced timestamp
#         from django.utils import timezone
#         knowledge_obj.content_hash = current_hash
#         knowledge_obj.last_synced_to_qdrant = timezone.now()
#         knowledge_obj.save(update_fields=['content_hash', 'last_synced_to_qdrant'])
        
#         print(f"✅ Synced {len(documents)} documents for property {property_id}")
        
#     except Exception as e:
#         print(f"❌ Error syncing to Qdrant: {str(e)}")
#         import traceback
#         traceback.print_exc()
#         raise


# def delete_property_from_qdrant(property_id: str):
#     """Delete all documents for a specific property from Qdrant"""
#     try:
#         qdrant_client.delete(
#             collection_name=COLLECTION_NAME,
#             points_selector=Filter(
#                 must=[
#                     FieldCondition(
#                         key="metadata.property_id",
#                         match=MatchValue(value=property_id)
#                     )
#                 ]
#             )
#         )
#         print(f"✅ Deleted all documents for property {property_id}")
        
#     except Exception as e:
#         print(f"⚠️ Error deleting from Qdrant (might not exist yet): {str(e)}")


# def search_property_knowledge(query: str, property_id: str, k: int = 3) -> List[Dict]:
#     """
#     Search Qdrant for relevant documents using LangChain
    
#     Args:
#         query: User's question
#         property_id: Filter by this property
#         k: Number of results to return
        
#     Returns:
#         List of relevant documents with content and metadata
#     """
#     try:
#         # Create vector store
#         vector_store = QdrantVectorStore(
#             client=qdrant_client,
#             collection_name=COLLECTION_NAME,
#             embedding=openai_embeddings
#         )
        
#         # Search with metadata filter
#         results = vector_store.similarity_search(
#             query=query,
#             k=k,
#             filter=Filter(
#                 must=[
#                     FieldCondition(
#                         key="metadata.property_id",
#                         match=MatchValue(value=property_id)
#                     )
#                 ]
#             )
#         )
        
#         # Format results
#         formatted_results = []
#         for doc in results:
#             formatted_results.append({
#                 "content": doc.page_content,
#                 "category": doc.metadata.get("category", ""),
#                 "property_name": doc.metadata.get("property_name", ""),
#             })
        
#         return formatted_results
        
#     except Exception as e:
#         print(f"❌ Error searching Qdrant: {str(e)}")
#         return []


# def generate_answer(query: str, context_docs: List[Dict], property_name: str) -> str:
#     """
#     Generate answer using LLM with retrieved context
    
#     Args:
#         query: User's question
#         context_docs: Retrieved documents from Qdrant
#         property_name: Name of the property
        
#     Returns:
#         Generated answer
#     """
#     try:
#         if not context_docs:
#             return "I don't have enough information to answer that question. Please contact the property manager for assistance."
        
#         # Build context from documents
#         context = "\n\n".join([doc["content"] for doc in context_docs])
        
#         # Create prompt
#         prompt = f"""You are a helpful assistant for guests staying at {property_name}. 
# Answer the guest's question based on the property information provided below. 
# Be friendly, concise, and helpful.

# Property Information:
# {context}

# Guest Question: {query}

# Answer:"""
        
#         # Generate response
#         response = llm.invoke(prompt)
#         return response.content
        
#     except Exception as e:
#         print(f"❌ Error generating answer: {str(e)}")
#         return "Sorry, I encountered an error. Please try again or contact support."


# def get_property_chunks_count(property_id: str) -> int:
#     """Get the number of chunks stored for a property"""
#     try:
#         # Try to scroll through points to count them
#         scroll_result = qdrant_client.scroll(
#             collection_name=COLLECTION_NAME,
#             scroll_filter=Filter(
#                 must=[
#                     FieldCondition(
#                         key="metadata.property_id",
#                         match=MatchValue(value=property_id)
#                     )
#                 ]
#             ),
#             limit=100
#         )
#         return len(scroll_result[0])
        
#     except Exception as e:
#         print(f"❌ Error counting chunks: {str(e)}")
#         return 0
import os
from typing import List, Dict
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_qdrant import QdrantVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, Filter, FieldCondition, MatchValue, PayloadSchemaType
from datetime import datetime
import hashlib
import json

# Initialize clients
openai_embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small",
    openai_api_key=os.getenv('OPENAI_API_KEY')
)

qdrant_client = QdrantClient(
    url=os.getenv('Qdrant_URL'),
    api_key=os.getenv('Qdrant_API_KEY')
)

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.7,
    openai_api_key=os.getenv('OPENAI_API_KEY')
)

COLLECTION_NAME = "airbnb"
EMBEDDING_DIMENSION = 1536


def initialize_collection():
    """Create Qdrant collection if it doesn't exist"""
    try:
        collections = qdrant_client.get_collections().collections
        collection_names = [col.name for col in collections]
        
        if COLLECTION_NAME not in collection_names:
            from qdrant_client.models import PayloadSchemaType
            
            # Create collection
            qdrant_client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=EMBEDDING_DIMENSION,
                    distance=Distance.COSINE
                )
            )
            print(f"✅ Created collection: {COLLECTION_NAME}")
            
            # Create payload index for property_id filtering
            qdrant_client.create_payload_index(
                collection_name=COLLECTION_NAME,
                field_name="metadata.property_id",
                field_schema=PayloadSchemaType.KEYWORD
            )
            print(f"✅ Created index on metadata.property_id")
        else:
            print(f"✅ Collection already exists: {COLLECTION_NAME}")
            
            # Ensure index exists even if collection already exists
            try:
                from qdrant_client.models import PayloadSchemaType
                qdrant_client.create_payload_index(
                    collection_name=COLLECTION_NAME,
                    field_name="metadata.property_id",
                    field_schema=PayloadSchemaType.KEYWORD
                )
                print(f"✅ Created/verified index on metadata.property_id")
            except Exception as e:
                # Index might already exist
                print(f"ℹ️ Index might already exist: {str(e)}")
            
    except Exception as e:
        print(f"❌ Error initializing collection: {str(e)}")
        raise


def create_documents_from_knowledge(knowledge_obj) -> List[Document]:
    """
    Create LangChain Documents from PropertyKnowledge object
    Each category becomes a separate document with metadata
    """
    documents = []
    property_id = str(knowledge_obj.property.id)
    property_name = knowledge_obj.property.name
    
    # Helper function to create document
    def add_document(category: str, text_parts: List[str]):
        text_parts = [part for part in text_parts if part and part.strip()]
        if text_parts:
            content = " ".join(text_parts)
            doc = Document(
                page_content=content,
                metadata={
                    "property_id": property_id,
                    "property_name": property_name,
                    "category": category,
                    "updated_at": datetime.now().isoformat()
                }
            )
            documents.append(doc)
    
    # 1. Check-in document
    check_in_parts = []
    if knowledge_obj.check_in_time:
        check_in_parts.append(f"Check-in time is {knowledge_obj.check_in_time}.")
    if knowledge_obj.check_in_instructions:
        check_in_parts.append(knowledge_obj.check_in_instructions)
    if knowledge_obj.door_code_info:
        check_in_parts.append(f"Door access: {knowledge_obj.door_code_info}")
    add_document("check_in", check_in_parts)
    
    # 2. Check-out document
    check_out_parts = []
    if knowledge_obj.check_out_time:
        check_out_parts.append(f"Check-out time is {knowledge_obj.check_out_time}.")
    if knowledge_obj.check_out_instructions:
        check_out_parts.append(knowledge_obj.check_out_instructions)
    add_document("check_out", check_out_parts)
    
    # 3. WiFi document
    wifi_parts = []
    if knowledge_obj.wifi_ssid:
        wifi_parts.append(f"WiFi network name (SSID) is {knowledge_obj.wifi_ssid}.")
    if knowledge_obj.wifi_password:
        wifi_parts.append(f"WiFi password is {knowledge_obj.wifi_password}.")
    if knowledge_obj.wifi_troubleshooting:
        wifi_parts.append(f"Troubleshooting: {knowledge_obj.wifi_troubleshooting}")
    add_document("wifi", wifi_parts)
    
    # 4. Parking document
    if knowledge_obj.parking_instructions:
        add_document("parking", [knowledge_obj.parking_instructions])
    
    # 5. House rules document
    if knowledge_obj.house_rules:
        add_document("house_rules", [knowledge_obj.house_rules])
    
    # 6. Cleaning document
    cleaning_parts = []
    if knowledge_obj.cleaning_schedule:
        cleaning_parts.append(f"Cleaning schedule: {knowledge_obj.cleaning_schedule}")
    if knowledge_obj.extra_cleaning_request:
        cleaning_parts.append(f"Extra cleaning request process: {knowledge_obj.extra_cleaning_request}")
    add_document("cleaning", cleaning_parts)
    
    # 7. Trash document
    if knowledge_obj.trash_instructions:
        add_document("trash", [knowledge_obj.trash_instructions])
    
    # 8. Emergency document
    emergency_parts = []
    if knowledge_obj.property_address:
        emergency_parts.append(f"Property address: {knowledge_obj.property_address}")
    if knowledge_obj.emergency_contacts:
        contacts_list = []
        for contact in knowledge_obj.emergency_contacts:
            name = contact.get('name', '')
            phone = contact.get('phone', '')
            role = contact.get('role', '')
            if name and phone:
                contact_str = f"{name} ({role}): {phone}" if role else f"{name}: {phone}"
                contacts_list.append(contact_str)
        if contacts_list:
            emergency_parts.append("Emergency contacts: " + ", ".join(contacts_list))
    add_document("emergency", emergency_parts)
    
    # 9. Appliances document
    if knowledge_obj.appliance_instructions:
        add_document("appliances", [knowledge_obj.appliance_instructions])
    
    return documents


def calculate_content_hash(knowledge_obj) -> str:
    """Calculate MD5 hash of knowledge content to detect changes"""
    content = {
        'check_in_instructions': knowledge_obj.check_in_instructions,
        'check_in_time': knowledge_obj.check_in_time,
        'door_code_info': knowledge_obj.door_code_info,
        'check_out_instructions': knowledge_obj.check_out_instructions,
        'check_out_time': knowledge_obj.check_out_time,
        'wifi_ssid': knowledge_obj.wifi_ssid,
        'wifi_password': knowledge_obj.wifi_password,
        'wifi_troubleshooting': knowledge_obj.wifi_troubleshooting,
        'parking_instructions': knowledge_obj.parking_instructions,
        'house_rules': knowledge_obj.house_rules,
        'cleaning_schedule': knowledge_obj.cleaning_schedule,
        'extra_cleaning_request': knowledge_obj.extra_cleaning_request,
        'trash_instructions': knowledge_obj.trash_instructions,
        'emergency_contacts': knowledge_obj.emergency_contacts,
        'property_address': knowledge_obj.property_address,
        'appliance_instructions': knowledge_obj.appliance_instructions,
    }
    content_str = json.dumps(content, sort_keys=True, default=str)
    return hashlib.md5(content_str.encode()).hexdigest()


def sync_property_to_qdrant(knowledge_obj):
    """
    Sync property knowledge to Qdrant using LangChain
    Only syncs if content has changed (using hash comparison)
    """
    property_id = str(knowledge_obj.property.id)
    print(f"🔄 Starting sync for property {property_id}")
    
    try:
        # Calculate current content hash
        current_hash = calculate_content_hash(knowledge_obj)
        
        # Check if content has changed
        if knowledge_obj.content_hash == current_hash:
            print(f"⏭️ Content unchanged for property {property_id}, skipping sync")
            return
        
        print(f"📝 Content changed, syncing to Qdrant...")
        
        # Step 1: Delete old documents for this property
        print(f"🗑️ Deleting old documents for property {property_id}")
        delete_property_from_qdrant(property_id)
        
        # Step 2: Create documents
        print(f"📝 Creating documents for property {property_id}")
        documents = create_documents_from_knowledge(knowledge_obj)
        
        if not documents:
            print(f"⚠️ No documents created for property {property_id} - no data to sync")
            return
        
        print(f"📦 Created {len(documents)} documents")
        
        # Step 3: Create vector store and add documents
        print(f"🔗 Connecting to Qdrant and adding documents...")
        vector_store = QdrantVectorStore(
            client=qdrant_client,
            collection_name=COLLECTION_NAME,
            embedding=openai_embeddings
        )
        
        # Add documents to Qdrant
        print(f"⬆️ Uploading to Qdrant...")
        ids = vector_store.add_documents(documents)
        print(f"✅ Added documents with IDs: {ids}")
        
        # Update hash and last_synced timestamp
        from django.utils import timezone
        knowledge_obj.content_hash = current_hash
        knowledge_obj.last_synced_to_qdrant = timezone.now()
        knowledge_obj.save(update_fields=['content_hash', 'last_synced_to_qdrant'])
        
        print(f"✅ Synced {len(documents)} documents for property {property_id}")
        
    except Exception as e:
        print(f"❌ Error syncing to Qdrant: {str(e)}")
        import traceback
        traceback.print_exc()
        raise


def delete_property_from_qdrant(property_id: str):
    """Delete all documents for a specific property from Qdrant"""
    try:
        qdrant_client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=Filter(
                must=[
                    FieldCondition(
                        key="metadata.property_id",
                        match=MatchValue(value=property_id)
                    )
                ]
            )
        )
        print(f"✅ Deleted all documents for property {property_id}")
        
    except Exception as e:
        print(f"⚠️ Error deleting from Qdrant (might not exist yet): {str(e)}")


def search_property_knowledge(query: str, property_id: str, k: int = 3) -> List[Dict]:
    """
    Search Qdrant for relevant documents using LangChain
    
    Args:
        query: User's question
        property_id: Filter by this property
        k: Number of results to return
        
    Returns:
        List of relevant documents with content and metadata
    """
    try:
        # Create vector store
        vector_store = QdrantVectorStore(
            client=qdrant_client,
            collection_name=COLLECTION_NAME,
            embedding=openai_embeddings
        )
        
        # Search with metadata filter
        results = vector_store.similarity_search(
            query=query,
            k=k,
            filter=Filter(
                must=[
                    FieldCondition(
                        key="metadata.property_id",
                        match=MatchValue(value=property_id)
                    )
                ]
            )
        )
        
        # Format results
        formatted_results = []
        for doc in results:
            formatted_results.append({
                "content": doc.page_content,
                "category": doc.metadata.get("category", ""),
                "property_name": doc.metadata.get("property_name", ""),
            })
        
        return formatted_results
        
    except Exception as e:
        print(f"❌ Error searching Qdrant: {str(e)}")
        return []


def generate_answer(query: str, context_docs: List[Dict], property_name: str) -> str:
    """
    Generate answer using LLM with retrieved context
    
    Args:
        query: User's question
        context_docs: Retrieved documents from Qdrant
        property_name: Name of the property
        
    Returns:
        Generated answer
    """
    try:
        if not context_docs:
            return "I don't have enough information to answer that question. Please contact the property manager for assistance."
        
        # Build context from documents
        context = "\n\n".join([doc["content"] for doc in context_docs])
        
        # Create prompt with strict instructions
        prompt = f"""You are a helpful assistant for guests staying at {property_name}. 

IMPORTANT: You can ONLY answer questions using the property information provided below. 
If the information needed to answer the question is NOT in the property information, you MUST respond with:
"I don't have that information. Please contact the property manager for assistance."

Do NOT make up, guess, or provide information that is not explicitly stated in the property information below.

Property Information:
{context}

Guest Question: {query}

Answer (ONLY if information is in Property Information above):"""
        
        # Generate response
        response = llm.invoke(prompt)
        return response.content
        
    except Exception as e:
        print(f"❌ Error generating answer: {str(e)}")
        return "Sorry, I encountered an error. Please try again or contact support."


def get_property_chunks_count(property_id: str) -> int:
    """Get the number of chunks stored for a property"""
    try:
        # Try to scroll through points to count them
        scroll_result = qdrant_client.scroll(
            collection_name=COLLECTION_NAME,
            scroll_filter=Filter(
                must=[
                    FieldCondition(
                        key="metadata.property_id",
                        match=MatchValue(value=property_id)
                    )
                ]
            ),
            limit=100
        )
        return len(scroll_result[0])
        
    except Exception as e:
        print(f"❌ Error counting chunks: {str(e)}")
        return 0