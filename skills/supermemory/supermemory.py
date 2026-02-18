#!/usr/bin/env python3

# Supermemory - Basic Implementation
# A memory management system for AI agents

import json
import os
import hashlib
import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

class SuperMemory:
    """Basic implementation of Supermemory for OpenClaw agents"""
    
    def __init__(self, storage_path: str = "./memory_store"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        
        # Initialize storage files
        self.memories_file = self.storage_path / "memories.json"
        self.knowledge_graph_file = self.storage_path / "knowledge_graph.json"
        self.config_file = self.storage_path / "config.json"
        
        # Load existing data
        self.memories = self._load_json(self.memories_file, [])
        self.knowledge_graph = self._load_json(self.knowledge_graph_file, {})
        self.config = self._load_json(self.config_file, {})
    
    def _load_json(self, file_path: Path, default: Any) -> Any:
        """Load JSON data from file"""
        if file_path.exists():
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return default
        return default
    
    def _save_json(self, file_path: Path, data: Any) -> None:
        """Save JSON data to file"""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)
    
    def _generate_id(self, content: str) -> str:
        """Generate unique ID for memory"""
        content_hash = hashlib.md5(content.encode()).hexdigest()
        timestamp = datetime.datetime.now().isoformat()
        return f"{content_hash[:8]}_{timestamp}"
    
    def store(self, content: Any, metadata: Dict[str, Any] = None, tags: List[str] = None) -> str:
        """Store information in memory"""
        memory_id = self._generate_id(str(content))
        
        memory = {
            "id": memory_id,
            "content": content,
            "metadata": metadata or {},
            "tags": tags or [],
            "timestamp": datetime.datetime.now().isoformat(),
            "type": type(content).__name__
        }
        
        self.memories.append(memory)
        self._save_json(self.memories_file, self.memories)
        
        print(f"Stored memory: {memory_id}")
        return memory_id
    
    def search(self, query: str, filters: Dict[str, Any] = None, limit: int = 10) -> List[Dict[str, Any]]:
        """Search memories using simple text matching"""
        query_lower = query.lower()
        results = []
        
        for memory in self.memories:
            # Simple relevance scoring
            content_str = str(memory["content"]).lower()
            score = 0
            
            # Check if query appears in content
            if query_lower in content_str:
                score += 1.0
            
            # Check tags
            for tag in memory.get("tags", []):
                if query_lower in tag.lower():
                    score += 0.5
            
            # Check metadata
            for key, value in memory.get("metadata", {}).items():
                if query_lower in str(value).lower():
                    score += 0.3
            
            # Apply filters
            if filters:
                filter_match = True
                for key, value in filters.items():
                    if key not in memory["metadata"] or memory["metadata"][key] != value:
                        filter_match = False
                        break
                if not filter_match:
                    continue
            
            if score > 0:
                results.append({
                    "memory": memory,
                    "score": score,
                    "relevance": score
                })
        
        # Sort by relevance
        results.sort(key=lambda x: x["score"], reverse=True)
        
        return results[:limit]
    
    def get_memory(self, memory_id: str) -> Optional[Dict[str, Any]]:
        """Get specific memory by ID"""
        for memory in self.memories:
            if memory["id"] == memory_id:
                return memory
        return None
    
    def update_memory(self, memory_id: str, updates: Dict[str, Any]) -> bool:
        """Update existing memory"""
        for i, memory in enumerate(self.memories):
            if memory["id"] == memory_id:
                self.memories[i].update(updates)
                self._save_json(self.memories_file, self.memories)
                return True
        return False
    
    def delete_memory(self, memory_id: str) -> bool:
        """Delete memory by ID"""
        for i, memory in enumerate(self.memories):
            if memory["id"] == memory_id:
                del self.memories[i]
                self._save_json(self.memories_file, self.memories)
                return True
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get memory statistics"""
        if not self.memories:
            return {
                "total_memories": 0,
                "storage_size": "0 KB",
                "avg_memory_size": "0 KB",
                "memory_types": {},
                "tag_count": 0
            }
        
        # Calculate storage size
        storage_size = self.memories_file.stat().st_size if self.memories_file.exists() else 0
        
        # Count memory types
        type_counts = {}
        for memory in self.memories:
            memory_type = memory.get("type", "unknown")
            type_counts[memory_type] = type_counts.get(memory_type, 0) + 1
        
        # Count unique tags
        all_tags = set()
        for memory in self.memories:
            all_tags.update(memory.get("tags", []))
        
        return {
            "total_memories": len(self.memories),
            "storage_size": f"{storage_size / 1024:.1f} KB",
            "avg_memory_size": f"{storage_size / len(self.memories) / 1024:.1f} KB",
            "memory_types": type_counts,
            "tag_count": len(all_tags)
        }
    
    def create_knowledge_graph(self) -> "KnowledgeGraph":
        """Create a knowledge graph from memories"""
        return KnowledgeGraph(self.memories)
    
    def backup(self, backup_path: str = None) -> str:
        """Create backup of memory store"""
        if backup_path is None:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = f"memory_backup_{timestamp}"
        
        backup_dir = Path(backup_path)
        backup_dir.mkdir(exist_ok=True)
        
        # Copy all files
        import shutil
        for file in self.storage_path.glob("*.json"):
            shutil.copy2(file, backup_dir / file.name)
        
        return str(backup_dir)
    
    def restore_from_backup(self, backup_path: str) -> bool:
        """Restore from backup"""
        backup_dir = Path(backup_path)
        if not backup_dir.exists():
            return False
        
        # Copy files back
        import shutil
        for file in backup_dir.glob("*.json"):
            shutil.copy2(file, self.storage_path / file.name)
        
        # Reload data
        self.memories = self._load_json(self.memories_file, [])
        self.knowledge_graph = self._load_json(self.knowledge_graph_file, {})
        self.config = self._load_json(self.config_file, {})
        
        return True

class KnowledgeGraph:
    """Simple knowledge graph implementation"""
    
    def __init__(self, memories: List[Dict[str, Any]]):
        self.memories = memories
        self.entities = {}
        self.relationships = []
        self._build_graph()
    
    def _build_graph(self):
        """Build knowledge graph from memories"""
        for memory in self.memories:
            # Extract entities (simplified)
            content = str(memory["content"])
            words = content.split()
            
            # Create entities from important words (simplified NLP)
            for word in words:
                if len(word) > 4 and word.isalpha():
                    if word not in self.entities:
                        self.entities[word] = {
                            "type": "concept",
                            "frequency": 0,
                            "memories": []
                        }
                    self.entities[word]["frequency"] += 1
                    self.entities[word]["memories"].append(memory["id"])
            
            # Create basic relationships (simplified)
            if len(words) > 1:
                for i in range(len(words) - 1):
                    if len(words[i]) > 4 and len(words[i+1]) > 4:
                        self.relationships.append({
                            "from": words[i],
                            "to": words[i+1],
                            "type": "follows",
                            "strength": 1
                        })
    
    def find_related(self, entity: str, depth: int = 1) -> Dict[str, Any]:
        """Find related entities"""
        if entity not in self.entities:
            return {}
        
        related = {
            "entity": entity,
            "direct_connections": [],
            "indirect_connections": []
        }
        
        # Find direct relationships
        for rel in self.relationships:
            if rel["from"] == entity or rel["to"] == entity:
                other_entity = rel["to"] if rel["from"] == entity else rel["from"]
                related["direct_connections"].append({
                    "entity": other_entity,
                    "relationship": rel["type"],
                    "strength": rel["strength"]
                })
        
        return related
    
    def get_entities(self) -> Dict[str, Any]:
        """Get all entities in the graph"""
        return self.entities
    
    def get_relationships(self) -> List[Dict[str, Any]]:
        """Get all relationships in the graph"""
        return self.relationships

def main():
    """CLI interface for Supermemory"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Supermemory - AI Memory Management")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Store command
    store_parser = subparsers.add_parser("store", help="Store information in memory")
    store_parser.add_argument("--content", required=True, help="Content to store")
    store_parser.add_argument("--metadata", help="JSON metadata")
    store_parser.add_argument("--tags", help="Comma-separated tags")
    
    # Search command
    search_parser = subparsers.add_parser("search", help="Search memories")
    search_parser.add_argument("--query", required=True, help="Search query")
    search_parser.add_argument("--filters", help="JSON filters")
    search_parser.add_argument("--limit", type=int, default=10, help="Result limit")
    
    # Stats command
    stats_parser = subparsers.add_parser("stats", help="Show memory statistics")
    
    # Backup command
    backup_parser = subparsers.add_parser("backup", help="Create backup")
    backup_parser.add_argument("--path", help="Backup path")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    memory = SuperMemory()
    
    if args.command == "store":
        metadata = json.loads(args.metadata) if args.metadata else None
        tags = args.tags.split(",") if args.tags else None
        memory_id = memory.store(args.content, metadata, tags)
        print(f"Stored memory with ID: {memory_id}")
    
    elif args.command == "search":
        filters = json.loads(args.filters) if args.filters else None
        results = memory.search(args.query, filters, args.limit)
        for i, result in enumerate(results, 1):
            print(f"\nResult {i} (score: {result['score']:.2f}):")
            print(f"Content: {result['memory']['content']}")
            print(f"ID: {result['memory']['id']}")
            print(f"Tags: {', '.join(result['memory']['tags'])}")
    
    elif args.command == "stats":
        stats = memory.get_stats()
        print("Memory Statistics:")
        print(f"Total memories: {stats['total_memories']}")
        print(f"Storage size: {stats['storage_size']}")
        print(f"Memory types: {json.dumps(stats['memory_types'], indent=2)}")
        print(f"Tag count: {stats['tag_count']}")
    
    elif args.command == "backup":
        backup_path = memory.backup(args.path)
        print(f"Backup created at: {backup_path}")

if __name__ == "__main__":
    main()