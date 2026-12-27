import logging
import uuid
from typing import Any, Callable, Dict, List, Optional

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

logger = logging.getLogger(__name__)

class RAGService:
    def __init__(self, gemini_client: Any, model: str, chroma_persist_directory: str,
                 embed: Optional[Callable[[List[str]], Any]] = None):
        """
        Initialize RAG service with a Gemini client and ChromaDB
        
        Args:
            gemini_client: google.genai.Client
            model: Name of the Gemini model that writes the answers
            chroma_persist_directory: Directory to persist ChromaDB data
            embed: Turns texts into vectors. By default all-MiniLM-L6-v2 on this machine,
                downloaded by ChromaDB the first time it is used
        """
        self.gemini_client = gemini_client
        self.model = model
        
        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(path=chroma_persist_directory)
        self.collection = self.chroma_client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )
        
        self.embed = embed or DefaultEmbeddingFunction()
        
        logger.info("RAG Service initialized successfully")
    
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts
        
        Args:
            texts: List of text strings to embed
            
        Returns:
            List of embedding vectors
        """
        try:
            return [list(map(float, vector)) for vector in self.embed(texts)]
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            raise
    
    def add_documents(self, documents: List[Dict[str, Any]]) -> List[str]:
        """
        Add documents to the vector database
        
        Args:
            documents: List of document dictionaries with 'text', 'metadata' keys
            
        Returns:
            List of document IDs
        """
        try:
            texts = [doc['text'] for doc in documents]
            metadatas = [doc.get('metadata', {}) for doc in documents]
            
            # Generate embeddings
            embeddings = self.generate_embeddings(texts)
            
            # Generate unique IDs
            ids = [str(uuid.uuid4()) for _ in documents]
            
            # Add to ChromaDB
            self.collection.add(
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Added {len(documents)} documents to vector database")
            return ids
            
        except Exception as e:
            logger.error(f"Error adding documents: {str(e)}")
            raise
    
    def search_documents(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search for relevant documents based on query
        
        Args:
            query: Search query
            n_results: Number of results to return
            
        Returns:
            List of relevant documents with metadata
        """
        try:
            # Generate query embedding
            query_embedding = self.generate_embeddings([query])[0]
            
            # Search in ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results
            )
            
            # Format results
            documents = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    documents.append({
                        'id': results['ids'][0][i],
                        'text': doc,
                        'metadata': results['metadatas'][0][i] if results['metadatas'][0] else {},
                        'distance': results['distances'][0][i] if results['distances'] and results['distances'][0] else None
                    })
            
            logger.info(f"Found {len(documents)} relevant documents for query")
            return documents
            
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            raise
    
    def generate_response(self, query: str, context_documents: List[Dict[str, Any]] = None, conversation_history: List[Dict[str, str]] = None) -> str:
        """
        Generate response using Gemini API with RAG context
        
        Args:
            query: User query
            context_documents: Relevant documents from vector search
            conversation_history: Previous conversation messages
            
        Returns:
            Generated response
        """
        try:
            # Build context from documents
            context = ""
            if context_documents:
                context = "\n\nRelevant Documents:\n"
                for i, doc in enumerate(context_documents, 1):
                    context += f"\n{i}. {doc['text']}\n"
            
            # Build conversation history
            history_context = ""
            if conversation_history:
                history_context = "\n\nConversation History:\n"
                for msg in conversation_history[-5:]:  # Last 5 messages
                    history_context += f"{msg['role']}: {msg['content']}\n"
            
            # Create prompt
            prompt = f"""You are a helpful AI assistant that can answer questions and summarize documents. 
Use the provided context and conversation history to give accurate and helpful responses.

{context}
{history_context}

User Question: {query}

Please provide a comprehensive and accurate response based on the available information. If the context doesn't contain enough information to fully answer the question, please say so and provide what information you can."""
            
            # Generate response using Gemini
            response = self.gemini_client.models.generate_content(model=self.model, contents=prompt)
            
            logger.info("Generated response using Gemini API")
            return response.text
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            raise
    
    def process_query(self, query: str, conversation_history: List[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        Process a complete RAG query: search + generate
        
        Args:
            query: User query
            conversation_history: Previous conversation messages
            
        Returns:
            Dictionary with response and metadata
        """
        try:
            # Search for relevant documents
            relevant_docs = self.search_documents(query)
            
            # Generate response
            response = self.generate_response(query, relevant_docs, conversation_history)
            
            return {
                'response': response,
                'relevant_documents': relevant_docs,
                'query': query
            }
            
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            raise
    
    def delete_documents(self, document_ids: List[str]) -> bool:
        """
        Delete documents from vector database
        
        Args:
            document_ids: List of document IDs to delete
            
        Returns:
            Success status
        """
        try:
            self.collection.delete(ids=document_ids)
            logger.info(f"Deleted {len(document_ids)} documents from vector database")
            return True
        except Exception as e:
            logger.error(f"Error deleting documents: {str(e)}")
            return False
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the document collection
        
        Returns:
            Collection statistics
        """
        try:
            count = self.collection.count()
            return {
                'document_count': count,
                'collection_name': self.collection.name
            }
        except Exception as e:
            logger.error(f"Error getting collection stats: {str(e)}")
            return {'document_count': 0, 'collection_name': 'documents'}

