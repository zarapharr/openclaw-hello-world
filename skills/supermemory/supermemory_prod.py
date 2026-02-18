#!/usr/bin/env python3

# Supermemory - Production Implementation
# Advanced memory management with vector search and knowledge graphs

import os
import json
import time
import uuid
import logging
import sqlite3
import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import nltk
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('supermemory')

@dataclass
class Memory:
    """Memory data structure"""
    id: str
    content: str
    content_type: str
    metadata: Dict[str, Any]
    tags: List[str]
    timestamp: str
    vector_embedding: Optional[List[float]] = None
    importance_score: float = 0.5
    access_count: int = 0
    last_accessed: Optional[str] = None
    relationships: List[str] = None
    
    def __post_init__(self):
        if self.relationships is None:
            self.relationships = []

@dataclass
class SearchResult:
    """Search result with relevance scoring"""
    memory: Memory
    score: float
    relevance_explanation: str
    search_method: str

class VectorStore:
    """Simple vector store for semantic search"""
    
    def __init__(self, embedding_dim: int = 300):
        self.embedding_dim = embedding_dim
        self.memories = {}
        self.vectors = []
        self.memory_ids = []
        self.vectorizer = None
        self._setup_vectorizer()
    
    def _setup_vectorizer(self):
        """Setup TF-IDF vectorizer for semantic embeddings"""
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')
        
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords')
        
        self.stemmer = PorterStemmer()
        self.stop_words = set(stopwords.words('english'))
        
        self.vectorizer = TfidfVectorizer(
            max_features=self.embedding_dim,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=1,
            max_df=0.8
        )
    
    def _preprocess_text(self, text: str) -> str:
        """Preprocess text for vectorization"""
        # Tokenize and stem
        tokens = word_tokenize(text.lower())
        tokens = [self.stemmer.stem(token) for token in tokens if token.isalpha()]
        tokens = [token for token in tokens if token not in self.stop_words]
        return ' '.join(tokens)
    
    def add_memory(self, memory: Memory, content: str) -> None:
        """Add memory to vector store"""
        processed_content = self._preprocess_text(content)
        
        # Create vector embedding
        if self.vectorizer.vocabulary_:
            vector = self.vectorizer.transform([processed_content]).toarray()[0]
        else:
            # First memory - fit and transform
            vector = self.vectorizer.fit_transform([processed_content]).toarray()[0]
        
        memory.vector_embedding = vector.tolist()
        self.memories[memory.id] = memory
        self.vectors.append(vector)
        self.memory_ids.append(memory.id)
        
        logger.debug(f"Added memory {memory.id} to vector store")
    
    def search(self, query: str, top_k: int = 10, threshold: float = 0.1) -> List[Tuple[Memory, float]]:
        """Semantic search using cosine similarity"""
        if not self.vectors:
            return []
        
        # Preprocess query
        processed_query = self._preprocess_text(query)
        
        # Transform query
        if self.vectorizer.vocabulary_:
            query_vector = self.vectorizer.transform([processed_query]).toarray()[0]
        else:
            return []
        
        # Calculate similarities
        vectors_matrix = np.array(self.vectors)
        similarities = cosine_similarity([query_vector], vectors_matrix)[0]
        
        # Get top results
        results = []
        for i, similarity in enumerate(similarities):
            if similarity >= threshold:
                memory_id = self.memory_ids[i]
                memory = self.memories[memory_id]
                results.append((memory, float(similarity)))
        
        # Sort by similarity and return top k
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

class KnowledgeGraph:
    """Knowledge graph for relationship mapping"""
    
    def __init__(self):
        self.entities = {}  # entity_id -> entity_data
        self.relationships = []  # List of relationship dicts
        self.entity_counter = 0
    
    def add_entity(self, name: str, entity_type: str, metadata: Dict = None) -> str:
        """Add entity to knowledge graph"""
        entity_id = f"entity_{self.entity_counter}"
        self.entity_counter += 1
        
        self.entities[entity_id] = {
            "id": entity_id,
            "name": name,
            "type": entity_type,
            "metadata": metadata or {},
            "created_at": datetime.now().isoformat(),
            "relationships": []
        }
        
        logger.debug(f"Added entity: {name} ({entity_type})")
        return entity_id
    
    def add_relationship(self, source_id: str, target_id: str, relationship_type: str, strength: float = 1.0) -> None:
        """Add relationship between entities"""
        if source_id not in self.entities or target_id not in self.entities:
            logger.warning(f"Invalid entity IDs: {source_id} -> {target_id}")
            return
        
        relationship = {
            "id": str(uuid.uuid4()),
            "source_id": source_id,
            "target_id": target_id,
            "type": relationship_type,
            "strength": strength,
            "created_at": datetime.now().isoformat()
        }
        
        self.relationships.append(relationship)
        self.entities[source_id]["relationships"].append(relationship["id"])
        self.entities[target_id]["relationships"].append(relationship["id"])
        
        logger.debug(f"Added relationship: {relationship_type} between {source_id} and {target_id}")
    
    def find_related(self, entity_id: str, depth: int = 1) -> List[Dict]:
        """Find related entities within specified depth"""
        if entity_id not in self.entities:
            return []
        
        related = []
        visited = set()
        queue = [(entity_id, 0)]
        
        while queue:
            current_id, current_depth = queue.pop(0)
            
            if current_depth > depth or current_id in visited:
                continue
            
            visited.add(current_id)
            
            if current_id != entity_id:
                related.append({
                    "entity": self.entities[current_id],
                    "depth": current_depth
                })
            
            # Find relationships
            for relationship in self.relationships:
                if relationship["source_id"] == current_id:
                    target_id = relationship["target_id"]
                    if target_id not in visited:
                        queue.append((target_id, current_depth + 1))
                elif relationship["target_id"] == current_id:
                    source_id = relationship["source_id"]
                    if source_id not in visited:
                        queue.append((source_id, current_depth + 1))
        
        return related

class SuperMemory:
    """Production-grade memory management system"""
    
    def __init__(self, storage_path: str = "./memory_store", embedding_dim: int = 300):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        
        # Database setup
        self.db_path = self.storage_path / "memories.db"
        self.vector_store = VectorStore(embedding_dim)
        self.knowledge_graph = KnowledgeGraph()
        
        # Initialize database
        self._init_database()
        
        # Load existing memories
        self._load_memories()
        
        logger.info(f"SuperMemory initialized at: {self.storage_path}")
    
    def _init_database(self) -> None:
        """Initialize SQLite database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create memories table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS memories (
                id TEXT PRIMARY KEY,
                content TEXT NOT NULL,
                content_type TEXT NOT NULL,
                metadata TEXT,
                tags TEXT,
                timestamp TEXT NOT NULL,
                vector_embedding TEXT,
                importance_score REAL DEFAULT 0.5,
                access_count INTEGER DEFAULT 0,
                last_accessed TEXT,
                relationships TEXT
            )
        ''')
        
        # Create entities table for knowledge graph
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS entities (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                metadata TEXT,
                created_at TEXT NOT NULL
            )
        ''')
        
        # Create relationships table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS relationships (
                id TEXT PRIMARY KEY,
                source_id TEXT NOT NULL,
                target_id TEXT NOT NULL,
                type TEXT NOT NULL,
                strength REAL DEFAULT 1.0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (source_id) REFERENCES entities (id),
                FOREIGN KEY (target_id) REFERENCES entities (id)
            )
        ''')
        
        # Create indices for performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_memories_timestamp ON memories (timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_memories_type ON memories (content_type)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_memories_tags ON memories (tags)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_entities_type ON entities (type)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_relationships_source ON relationships (source_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_relationships_target ON relationships (target_id)')
        
        conn.commit()
        conn.close()
        
        logger.info("Database initialized successfully")
    
    def store(self, content: str, content_type: str = "text", metadata: Dict = None, tags: List[str] = None) -> str:
        """Store content in memory"""
        memory_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        
        memory = Memory(
            id=memory_id,
            content=content,
            content_type=content_type,
            metadata=metadata or {},
            tags=tags or [],
            timestamp=timestamp
        )
        
        # Add to vector store
        self.vector_store.add_memory(memory, content)
        
        # Save to database
        self._save_memory_to_db(memory)
        
        # Extract entities and build knowledge graph
        self._extract_entities_from_memory(memory)
        
        logger.info(f"Stored memory: {memory_id}")
        return memory_id
    
    def _save_memory_to_db(self, memory: Memory) -> None:
        """Save memory to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO memories (id, content, content_type, metadata, tags, timestamp, 
                                vector_embedding, importance_score, access_count, last_accessed, relationships)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            memory.id,
            memory.content,
            memory.content_type,
            json.dumps(memory.metadata),
            json.dumps(memory.tags),
            memory.timestamp,
            json.dumps(memory.vector_embedding) if memory.vector_embedding else None,
            memory.importance_score,
            memory.access_count,
            memory.last_accessed,
            json.dumps(memory.relationships)
        ))
        
        conn.commit()
        conn.close()
        
        logger.debug(f"Saved memory {memory.id} to database")
    
    def search(self, query: str, search_mode: str = "hybrid", filters: Dict = None, limit: int = 10) -> List[SearchResult]:
        """Search memories using multiple methods"""
        results = []
        
        if search_mode in ["semantic", "hybrid"]:
            semantic_results = self._semantic_search(query, limit, filters)
            results.extend(semantic_results)
        
        if search_mode in ["keyword", "hybrid"]:
            keyword_results = self._keyword_search(query, limit, filters)
            results.extend(keyword_results)
        
        if search_mode in ["fuzzy", "hybrid"]:
            fuzzy_results = self._fuzzy_search(query, limit, filters)
            results.extend(fuzzy_results)
        
        # Remove duplicates and sort by score
        seen_ids = set()
        unique_results = []
        
        for result in sorted(results, key=lambda x: x.score, reverse=True):
            if result.memory.id not in seen_ids:
                unique_results.append(result)
                seen_ids.add(result.memory.id)
        
        return unique_results[:limit]

# CLI Interface
def main():
    """CLI interface for Supermemory"""
    parser = argparse.ArgumentParser(description="Supermemory - Advanced Memory Management")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Store command
    store_parser = subparsers.add_parser("store", help="Store content in memory")
    store_parser.add_argument("--content", required=True, help="Content to store")
    store_parser.add_argument("--content-type", default="text", help="Content type")
    store_parser.add_argument("--metadata", help="JSON metadata")
    store_parser.add_argument("--tags", help="Comma-separated tags")
    
    # Search command
    search_parser = subparsers.add_parser("search", help="Search memories")
    search_parser.add_argument("--query", required=True, help="Search query")
    search_parser.add_argument("--mode", choices=["semantic", "keyword", "fuzzy", "hybrid"], default="hybrid", help="Search mode")
    search_parser.add_argument("--filters", help="JSON filters")
    search_parser.add_argument("--limit", type=int, default=10, help="Result limit")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    memory = SuperMemory()
    
    if args.command == "store":
        metadata = json.loads(args.metadata) if args.metadata else None
        tags = args.tags.split(",") if args.tags else None
        
        memory_id = memory.store(
            content=args.content,
            content_type=args.content_type,
            metadata=metadata,
            tags=tags
        )
        
        print(f"✅ Memory stored with ID: {memory_id}")
    
    elif args.command == "search":
        filters = json.loads(args.filters) if args.filters else None
        
        results = memory.search(
            query=args.query,
            search_mode=args.mode,
            filters=filters,
            limit=args.limit
        )
        
        if not results:
            print("No memories found.")
        else:
            print(f"Found {len(results)} memories:")
            print("=" * 60)
            
            for i, result in enumerate(results, 1):
                print(f"\n{i}. Memory ID: {result.memory.id}")
                print(f"   Score: {result.score:.3f}")
                print(f"   Method: {result.search_method}")
                print(f"   Content: {result.memory.content[:100]}...")
                print(f"   Tags: {', '.join(result.memory.tags)}")
                print(f"   Type: {result.memory.content_type}")
                print(f"   Timestamp: {result.memory.timestamp}")

if __name__ == "__main__":
    main()