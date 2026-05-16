"""
Vector Store Manager for RAG
Manages ChromaDB vector store for incident knowledge base and log embeddings
"""

from typing import List, Dict, Any, Optional
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from loguru import logger
import os

from config.settings import settings


class VectorStoreManager:
    """
    Manages vector store for RAG-powered context retrieval
    Stores and retrieves:
    - Historical incident data
    - Runbooks and documentation
    - Log patterns and signatures
    """
    
    def __init__(self):
        self.embeddings = self._initialize_embeddings()
        self.persist_directory = settings.CHROMA_PERSIST_DIRECTORY
        self.vector_store: Optional[Chroma] = None
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len
        )
        
        logger.info("Vector Store Manager initialized")
    
    def _initialize_embeddings(self) -> OpenAIEmbeddings:
        """Initialize embeddings model"""
        llm_config = settings.get_llm_config()
        
        if llm_config["provider"] == "azure":
            return OpenAIEmbeddings(
                azure_endpoint=llm_config["azure_endpoint"],
                api_key=llm_config["api_key"],
                azure_deployment=settings.EMBEDDING_MODEL,
                api_version=llm_config["api_version"]
            )
        else:
            return OpenAIEmbeddings(
                api_key=llm_config["api_key"],
                model=settings.EMBEDDING_MODEL
            )
    
    async def initialize(self):
        """Initialize or load existing vector store"""
        try:
            # Create persist directory if it doesn't exist
            os.makedirs(self.persist_directory, exist_ok=True)
            
            # Try to load existing vector store
            if os.path.exists(os.path.join(self.persist_directory, "chroma.sqlite3")):
                logger.info("Loading existing vector store")
                self.vector_store = Chroma(
                    persist_directory=self.persist_directory,
                    embedding_function=self.embeddings
                )
            else:
                logger.info("Creating new vector store")
                self.vector_store = Chroma(
                    persist_directory=self.persist_directory,
                    embedding_function=self.embeddings
                )
                
                # Initialize with sample knowledge base
                await self._initialize_knowledge_base()
            
            logger.info("Vector store initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing vector store: {e}")
            logger.warning("Vector store initialization failed - service will start without RAG capabilities")
            # Don't raise - allow service to start without vector store
            self.vector_store = None
    
    async def _initialize_knowledge_base(self):
        """Initialize vector store with sample runbooks and knowledge"""
        
        sample_documents = [
            Document(
                page_content="""
                Database Connection Pool Exhaustion Runbook
                
                Symptoms:
                - "Connection pool exhausted" errors in logs
                - Increased response times
                - HTTP 500 errors
                - Database timeout errors
                
                Root Causes:
                - Connection leaks (connections not properly closed)
                - Insufficient pool size for load
                - Long-running queries holding connections
                - Database performance issues
                
                Resolution Steps:
                1. Check current pool size and active connections
                2. Identify long-running queries
                3. Look for connection leaks in application code
                4. Increase pool size if needed
                5. Implement connection timeout policies
                6. Add connection pooling monitoring
                
                Prevention:
                - Use try-with-resources for connections
                - Set appropriate connection timeouts
                - Monitor pool metrics
                - Implement circuit breakers
                """,
                metadata={"type": "runbook", "category": "database", "severity": "high"}
            ),
            Document(
                page_content="""
                Memory Leak Detection and Resolution
                
                Symptoms:
                - Gradual increase in memory usage
                - OutOfMemoryError exceptions
                - Application slowdown over time
                - Frequent garbage collection
                
                Root Causes:
                - Objects not being garbage collected
                - Static collections growing unbounded
                - Thread leaks
                - Unclosed resources (streams, connections)
                
                Resolution Steps:
                1. Analyze heap dump
                2. Identify objects consuming most memory
                3. Check for static collections
                4. Review resource management
                5. Restart affected services
                6. Deploy fix
                
                Prevention:
                - Regular heap dump analysis
                - Memory profiling in testing
                - Proper resource management
                - Bounded caches and collections
                """,
                metadata={"type": "runbook", "category": "memory", "severity": "high"}
            ),
            Document(
                page_content="""
                High CPU Usage Investigation
                
                Symptoms:
                - CPU usage above 80%
                - Slow response times
                - Thread contention
                - Application unresponsiveness
                
                Root Causes:
                - Infinite loops
                - Inefficient algorithms
                - Thread deadlocks
                - Excessive garbage collection
                - External service delays causing thread buildup
                
                Resolution Steps:
                1. Take thread dump
                2. Analyze CPU-consuming threads
                3. Check for deadlocks
                4. Review recent code changes
                5. Scale horizontally if needed
                6. Optimize identified bottlenecks
                
                Prevention:
                - Performance testing
                - Code reviews
                - CPU monitoring and alerting
                - Thread pool tuning
                """,
                metadata={"type": "runbook", "category": "performance", "severity": "medium"}
            ),
            Document(
                page_content="""
                Network Latency and Timeout Issues
                
                Symptoms:
                - Connection timeout errors
                - Slow API responses
                - Intermittent failures
                - Circuit breaker activations
                
                Root Causes:
                - Network congestion
                - DNS resolution issues
                - Firewall/security group misconfigurations
                - Downstream service problems
                - Geographic distance
                
                Resolution Steps:
                1. Check network connectivity
                2. Verify DNS resolution
                3. Test downstream services
                4. Review firewall rules
                5. Check for packet loss
                6. Implement retry logic
                
                Prevention:
                - Network monitoring
                - Timeout configuration
                - Circuit breakers
                - Service mesh implementation
                - Geographic distribution
                """,
                metadata={"type": "runbook", "category": "network", "severity": "medium"}
            )
        ]
        
        # Add documents to vector store
        await self.add_documents(sample_documents)
        
        logger.info(f"Initialized knowledge base with {len(sample_documents)} documents")
    
    async def add_documents(self, documents: List[Document]):
        """Add documents to vector store"""
        try:
            # Split documents into chunks
            split_docs = self.text_splitter.split_documents(documents)
            
            # Add to vector store
            self.vector_store.add_documents(split_docs)
            
            logger.info(f"Added {len(split_docs)} document chunks to vector store")
            
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {e}")
            raise
    
    async def similarity_search(
        self,
        query: str,
        k: int = 5,
        filter: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """
        Perform similarity search in vector store
        
        Args:
            query: Search query
            k: Number of results to return
            filter: Metadata filter
            
        Returns:
            List of relevant documents
        """
        try:
            if filter:
                results = self.vector_store.similarity_search(
                    query,
                    k=k,
                    filter=filter
                )
            else:
                results = self.vector_store.similarity_search(query, k=k)
            
            logger.info(f"Found {len(results)} relevant documents for query: {query[:50]}...")
            
            return results
            
        except Exception as e:
            logger.error(f"Error performing similarity search: {e}")
            return []
    
    async def get_relevant_context(
        self,
        incident_description: str,
        error_messages: List[str],
        k: int = 3
    ) -> str:
        """
        Get relevant context from knowledge base for incident analysis
        
        Args:
            incident_description: Description of the incident
            error_messages: List of error messages
            k: Number of relevant documents to retrieve
            
        Returns:
            Formatted context string
        """
        try:
            # Combine incident description and error messages for search
            search_query = f"{incident_description}\n" + "\n".join(error_messages)
            
            # Search for relevant documents
            relevant_docs = await self.similarity_search(search_query, k=k)
            
            # Format context
            context_parts = []
            for i, doc in enumerate(relevant_docs, 1):
                context_parts.append(f"--- Relevant Knowledge {i} ---")
                context_parts.append(doc.page_content)
                context_parts.append(f"Metadata: {doc.metadata}")
                context_parts.append("")
            
            context = "\n".join(context_parts)
            
            logger.info(f"Retrieved {len(relevant_docs)} relevant context documents")
            
            return context
            
        except Exception as e:
            logger.error(f"Error getting relevant context: {e}")
            return "No relevant context found."

 
