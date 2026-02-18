---
name: supermemory
description: Advanced memory management and knowledge base system for AI agents. Provides persistent memory storage, semantic search, knowledge graph construction, and intelligent information retrieval. Use when you need to maintain long-term memory, build knowledge bases, or create searchable information repositories.
---

# Supermemory

Supermemory is an advanced memory management system designed specifically for AI agents. It provides persistent storage, semantic search capabilities, knowledge graph construction, and intelligent information retrieval to help agents maintain and access knowledge over time.

## Features

- **Persistent Memory Storage**: Store and retrieve information across sessions
- **Semantic Search**: Find relevant information using natural language queries
- **Knowledge Graphs**: Build interconnected knowledge structures
- **Vector Embeddings**: Semantic similarity search using embeddings
- **Hierarchical Memory**: Organize memory in hierarchical structures
- **Contextual Retrieval**: Retrieve information based on current context
- **Memory Compression**: Compress and summarize large amounts of information
- **Multi-modal Storage**: Store text, images, and structured data
- **Privacy Controls**: Secure memory with encryption and access controls

## Installation

```bash
# Install via pip
pip install supermemory

# Or install from source
git clone https://github.com/supermemory/supermemory.git
cd supermemory
pip install -e .

# Install dependencies
pip install numpy pandas scikit-learn sentence-transformers chromadb
```

## Quick Start

### Initialize Supermemory
```python
from supermemory import SuperMemory

# Initialize with default configuration
memory = SuperMemory()

# Or with custom configuration
memory = SuperMemory(
    storage_path="./memory_store",
    embedding_model="all-MiniLM-L6-v2",
    max_memory_size="10GB",
    compression_enabled=True
)
```

### Store Information
```python
# Store simple text
memory.store(
    content="OpenClaw is an AI agent platform built on OpenClaw.",
    metadata={"topic": "AI", "platform": "OpenClaw"},
    tags=["ai", "platform", "technology"]
)

# Store structured data
memory.store(
    content={
        "name": "Cedar Ridge Farm",
        "type": "Agricultural Business",
        "location": "Texas",
        "focus": "Sustainable farming"
    },
    metadata={"category": "business", "type": "farm"},
    tags=["farm", "agriculture", "sustainable"]
)
```

### Search Memory
```python
# Semantic search
results = memory.search("What do you know about AI platforms?")
for result in results:
    print(f"Content: {result.content}")
    print(f"Relevance: {result.score}")
    print(f"Metadata: {result.metadata}")
    print("---")

# Search with filters
results = memory.search(
    "farming techniques",
    filters={"category": "business", "type": "farm"}
)
```

### Build Knowledge Graphs
```python
# Create knowledge graph
kg = memory.create_knowledge_graph()

# Add entities and relationships
kg.add_entity("OpenClaw", "AI Platform", {"founded": 2023})
kg.add_entity("AI Agents", "Technology", {"type": "software"})
kg.add_relationship("OpenClaw", "hosts", "AI Agents")

# Query knowledge graph
related = kg.find_related("OpenClaw", depth=2)
```

## Advanced Features

### Contextual Memory
```python
# Store with context
memory.store(
    content="The meeting discussed Q4 sales targets",
    context={
        "session_id": "meeting_001",
        "timestamp": "2024-01-15T10:00:00Z",
        "participants": ["Alice", "Bob", "Charlie"],
        "location": "Conference Room A"
    },
    metadata={"type": "meeting", "quarter": "Q4"}
)

# Retrieve with context
results = memory.search(
    "sales targets",
    context_filter={"session_id": "meeting_001"}
)
```

### Memory Compression
```python
# Enable compression for large memories
memory.enable_compression(threshold=1000)

# Store large documents
with open("large_document.txt", "r") as f:
    content = f.read()
    memory.store(content, compress=True)

# Retrieve with automatic decompression
results = memory.search("key topics from the document")
```

### Multi-modal Storage
```python
# Store images with descriptions
memory.store_image(
    image_path="farm_aerial.jpg",
    description="Aerial view of Cedar Ridge Farm showing crop rotation patterns",
    metadata={"type": "aerial_photo", "farm": "cedar_ridge"}
)

# Search images by description
image_results = memory.search_images("farm layout and crop patterns")
```

### Memory Analytics
```python
# Get memory statistics
stats = memory.get_stats()
print(f"Total memories: {stats['total_memories']}")
print(f"Storage used: {stats['storage_size']}")
print(f"Average memory size: {stats['avg_memory_size']}")

# Memory usage patterns
patterns = memory.analyze_patterns()
print(f"Most active topics: {patterns['top_topics']}")
print(f"Memory growth rate: {patterns['growth_rate']}")
```

## Configuration

Create a configuration file at `~/.supermemory/config.yaml`:

```yaml
storage:
  path: "./memory_store"
  max_size: "10GB"
  backup_enabled: true
  backup_interval: "24h"

embeddings:
  model: "all-MiniLM-L6-v2"
  dimension: 384
  batch_size: 32

search:
  default_limit: 10
  similarity_threshold: 0.7
  rerank_enabled: true

compression:
  enabled: true
  threshold: 500
  method: "summary"

security:
  encryption_enabled: true
  access_control: true
  audit_log: true
```

## Integration with OpenClaw

### As a Memory Backend
```python
# OpenClaw skill integration
from supermemory import SuperMemory
import json

class MemorySkill:
    def __init__(self):
        self.memory = SuperMemory(storage_path="./openclaw_memory")
    
    def store_information(self, content, metadata=None, tags=None):
        """Store information in supermemory"""
        return self.memory.store(
            content=content,
            metadata=metadata or {},
            tags=tags or []
        )
    
    def search_memory(self, query, filters=None, limit=10):
        """Search stored memories"""
        results = self.memory.search(
            query=query,
            filters=filters,
            limit=limit
        )
        return [
            {
                "content": r.content,
                "score": r.score,
                "metadata": r.metadata,
                "timestamp": r.timestamp
            }
            for r in results
        ]
    
    def get_related_content(self, topic, depth=2):
        """Get related content using knowledge graph"""
        kg = self.memory.create_knowledge_graph()
        related = kg.find_related(topic, depth=depth)
        return related
```

### Memory-Powered Skills
```python
# Example: Memory-enhanced farm management
class FarmMemorySkill:
    def __init__(self):
        self.memory = SuperMemory(storage_path="./farm_memory")
    
    def log_farm_activity(self, activity, details):
        """Log farm activities with rich context"""
        self.memory.store(
            content=f"{activity}: {details}",
            metadata={
                "type": "farm_activity",
                "activity_type": activity,
                "timestamp": datetime.now().isoformat()
            },
            tags=["farm", "activity", activity.lower()]
        )
    
    def get_farm_insights(self, query):
        """Get insights from farm history"""
        results = self.memory.search(
            query,
            filters={"type": "farm_activity"}
        )
        
        # Analyze patterns
        activities = [r.content for r in results]
        insights = self.analyze_farm_patterns(activities)
        return insights
    
    def analyze_farm_patterns(self, activities):
        """Analyze farm activity patterns"""
        # Implementation for pattern analysis
        return {
            "most_common_activities": self.get_top_activities(activities),
            "seasonal_patterns": self.get_seasonal_patterns(activities),
            "efficiency_trends": self.get_efficiency_trends(activities)
        }
```

## Performance Optimization

### Indexing Strategies
```python
# Create custom indexes
memory.create_index("timestamp_index", on="timestamp")
memory.create_index("tag_index", on="tags", type="multi_value")
memory.create_index("metadata_index", on="metadata.category")

# Use composite indexes for complex queries
memory.create_index("compound_index", on=["tags", "metadata.type"])
```

### Caching
```python
# Enable query result caching
memory.enable_cache(
    max_size="1GB",
    ttl="1h",
    cache_similar_queries=True
)

# Pre-compute common queries
memory.precompute(
    queries=["farm activities", "crop planning", "equipment maintenance"],
    refresh_interval="30min"
)
```

### Memory Management
```python
# Set memory limits
memory.set_limits(
    max_memories=100000,
    max_storage_size="50GB",
    compression_threshold=1000
)

# Automatic cleanup
memory.enable_auto_cleanup(
    old_memories_threshold="90 days",
    low_relevance_threshold=0.1,
    compression_enabled=True
)
```

## Advanced Search Features

### Semantic Similarity
```python
# Find semantically similar content
results = memory.semantic_search(
    "sustainable farming practices",
    similarity_threshold=0.8,
    top_k=20
)
```

### Temporal Search
```python
# Search within time ranges
results = memory.temporal_search(
    "harvest activities",
    start_date="2024-01-01",
    end_date="2024-12-31",
    time_field="timestamp"
)
```

### Fuzzy Search
```python
# Handle typos and variations
results = memory.fuzzy_search(
    "organc farmng",  # Intentional typos
    max_distance=2,
    field="content"
)
```

## Privacy and Security

### Data Encryption
```python
# Enable encryption
memory.enable_encryption(
    key_provider="environment",  # Get key from env var
    algorithm="AES-256-GCM"
)

# Store sensitive data
memory.store_encrypted(
    content="Sensitive farm financial data",
    sensitivity_level="high",
    access_groups=["farm_owners", "accountants"]
)
```

### Access Control
```python
# Set up role-based access
memory.set_access_control(
    roles={
        "admin": ["read", "write", "delete"],
        "user": ["read", "write"],
        "viewer": ["read"]
    }
)

# Store with access restrictions
memory.store_with_access(
    content="Confidential crop yield data",
    required_role="admin",
    metadata={"classification": "confidential"}
)
```

## Monitoring and Maintenance

### Health Checks
```python
# Regular health checks
health_status = memory.health_check()
print(f"Storage health: {health_status['storage']}")
print(f"Index health: {health_status['indexes']}")
print(f"Memory usage: {health_status['memory_usage']}")

# Performance metrics
metrics = memory.get_metrics()
print(f"Average query time: {metrics['avg_query_time']}")
print(f"Cache hit rate: {metrics['cache_hit_rate']}")
```

### Backup and Recovery
```python
# Automated backups
memory.enable_backup(
    interval="24h",
    retention="30 days",
    compression=True
)

# Manual backup
backup_path = memory.create_backup()
print(f"Backup created at: {backup_path}")

# Restore from backup
memory.restore_from_backup(backup_path)
```

## When to Use Supermemory

- **Long-term Memory**: When agents need to remember information across sessions
- **Knowledge Management**: Building organized knowledge bases
- **Contextual Understanding**: Maintaining context over extended conversations
- **Pattern Recognition**: Identifying patterns in stored information
- **Semantic Search**: Finding relevant information using natural language
- **Multi-session Learning**: Accumulating knowledge over time
- **Complex Reasoning**: Using stored knowledge for decision-making

## Comparison with Alternatives

- **Vector Databases (Pinecone, Weaviate)**: Specialized for vector search, less integrated memory management
- **Traditional Databases**: Good for structured data, limited semantic capabilities
- **File Systems**: Simple storage, no search or organization features
- **Redis**: Fast caching, limited persistent storage and search

Supermemory is best when you need integrated memory management with semantic search, knowledge graphs, and AI-agent-specific features.