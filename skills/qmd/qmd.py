#!/usr/bin/env python3

# QMD - Query Markdown - Basic Implementation
# Fast local search for markdown files

import os
import re
import json
import glob
import argparse
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

class QMDSearch:
    """Basic QMD search implementation"""
    
    def __init__(self, index_path: str = "./qmd_index"):
        self.index_path = Path(index_path)
        self.index_path.mkdir(exist_ok=True)
        
        # Index files
        self.files_index = self.index_path / "files.json"
        self.content_index = self.index_path / "content.json"
        self.metadata_index = self.index_path / "metadata.json"
        
        # Load existing index
        self.files = self._load_json(self.files_index, {})
        self.content_index_data = self._load_json(self.content_index, {})
        self.metadata = self._load_json(self.metadata_index, {})
    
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
    
    def _parse_markdown(self, content: str) -> Dict[str, Any]:
        """Parse markdown content and extract structure"""
        # Extract headers
        headers = re.findall(r'^(#{1,6})\s+(.+)$', content, re.MULTILINE)
        
        # Extract code blocks
        code_blocks = re.findall(r'```[\s\S]*?```', content)
        
        # Extract links
        links = re.findall(r'\[([^\]]+)\]\(([^\)]+)\)', content)
        
        # Extract metadata (YAML frontmatter)
        metadata = {}
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                try:
                    import yaml
                    metadata = yaml.safe_load(parts[1]) or {}
                except ImportError:
                    # Fallback to simple parsing if yaml not available
                    pass
        
        return {
            "headers": headers,
            "code_blocks": len(code_blocks),
            "links": links,
            "metadata": metadata,
            "word_count": len(content.split()),
            "line_count": len(content.split('\n'))
        }
    
    def index_file(self, file_path: str) -> bool:
        """Index a single markdown file"""
        try:
            path = Path(file_path)
            if not path.exists() or not path.is_file():
                return False
            
            # Read file content
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Parse markdown
            parsed = self._parse_markdown(content)
            
            # Create file record
            file_record = {
                "path": str(path),
                "name": path.name,
                "size": path.stat().st_size,
                "modified": datetime.fromtimestamp(path.stat().st_mtime).isoformat(),
                "word_count": parsed["word_count"],
                "line_count": parsed["line_count"],
                "headers": parsed["headers"],
                "code_blocks": parsed["code_blocks"],
                "links": parsed["links"],
                "metadata": parsed["metadata"]
            }
            
            # Index content by chunks
            chunk_size = 500  # words per chunk
            words = content.split()
            chunks = []
            
            for i in range(0, len(words), chunk_size):
                chunk = ' '.join(words[i:i + chunk_size])
                chunks.append({
                    "chunk_id": f"{path.name}_chunk_{i // chunk_size}",
                    "content": chunk,
                    "start_word": i,
                    "end_word": min(i + chunk_size, len(words))
                })
            
            # Store in index
            self.files[str(path)] = file_record
            self.content_index_data[str(path)] = {
                "content": content,
                "chunks": chunks,
                "parsed": parsed
            }
            
            return True
            
        except Exception as e:
            print(f"Error indexing {file_path}: {e}")
            return False
    
    def index_directory(self, directory_path: str, patterns: List[str] = None, exclude_dirs: List[str] = None) -> int:
        """Index all markdown files in a directory"""
        if patterns is None:
            patterns = ["*.md", "*.txt", "*.rst"]
        
        if exclude_dirs is None:
            exclude_dirs = [".git", "node_modules", "__pycache__", "archive"]
        
        directory = Path(directory_path)
        if not directory.exists() or not directory.is_dir():
            return 0
        
        indexed_count = 0
        
        for pattern in patterns:
            for file_path in directory.rglob(pattern):
                # Skip excluded directories
                if any(excluded in str(file_path) for excluded in exclude_dirs):
                    continue
                
                if self.index_file(str(file_path)):
                    indexed_count += 1
        
        # Save index
        self._save_json(self.files_index, self.files)
        self._save_json(self.content_index, self.content_index_data)
        
        print(f"Indexed {indexed_count} files from {directory_path}")
        return indexed_count
    
    def search(self, query: str, search_mode: str = "hybrid", fuzzy: bool = False, 
               filters: Dict[str, Any] = None, limit: int = 10) -> List[Dict[str, Any]]:
        """Search indexed content"""
        if not self.files:
            return []
        
        results = []
        query_lower = query.lower()
        query_words = query_lower.split()
        
        for file_path, file_record in self.files.items():
            score = 0
            content_data = self.content_index_data.get(file_path, {})
            content = content_data.get("content", "")
            content_lower = content.lower()
            
            # Keyword search
            if search_mode in ["keyword", "hybrid"]:
                # Exact match scoring
                if query_lower in content_lower:
                    score += 2.0
                
                # Word-based scoring
                for word in query_words:
                    word_count = content_lower.count(word)
                    score += word_count * 0.5
                
                # Title/header scoring
                if query_lower in file_record["name"].lower():
                    score += 1.5
                
                # Header scoring
                for header_level, header_text in file_record.get("headers", []):
                    if query_lower in header_text.lower():
                        score += 1.0 / int(len(header_level))  # Higher score for higher-level headers
            
            # Semantic search (simplified)
            if search_mode in ["semantic", "hybrid"]:
                # Simple semantic scoring based on related terms
                related_terms = self._get_related_terms(query)
                for term in related_terms:
                    if term in content_lower:
                        score += 0.3
            
            # Apply filters
            if filters:
                filter_match = True
                for key, value in filters.items():
                    if key == "date_after":
                        file_date = datetime.fromisoformat(file_record["modified"])
                        filter_date = datetime.fromisoformat(value)
                        if file_date < filter_date:
                            filter_match = False
                            break
                    elif key == "date_before":
                        file_date = datetime.fromisoformat(file_record["modified"])
                        filter_date = datetime.fromisoformat(value)
                        if file_date > filter_date:
                            filter_match = False
                            break
                    elif key in file_record["metadata"] and file_record["metadata"][key] != value:
                        filter_match = False
                        break
                
                if not filter_match:
                    continue
            
            if score > 0:
                # Create snippet
                snippet = self._create_snippet(content, query, context_lines=2)
                
                results.append({
                    "file": file_path,
                    "title": file_record["name"].replace('.md', '').replace('.txt', '').replace('.rst', ''),
                    "snippet": snippet,
                    "score": score,
                    "metadata": file_record["metadata"],
                    "modified": file_record["modified"],
                    "word_count": file_record["word_count"],
                    "headers": file_record["headers"]
                })
        
        # Sort by score
        results.sort(key=lambda x: x["score"], reverse=True)
        
        return results[:limit]
    
    def _get_related_terms(self, query: str) -> List[str]:
        """Get related terms for semantic search (simplified)"""
        # Simple synonym/related term mapping
        related_map = {
            "farm": ["agriculture", "farming", "crops", "livestock"],
            "planting": ["seeding", "sowing", "cultivation"],
            "harvest": ["harvesting", "gathering", "collection"],
            "equipment": ["machinery", "tools", "implements"],
            "soil": ["dirt", "earth", "ground"],
            "weather": ["climate", "conditions", "forecast"],
            "crop": ["plant", "produce", "yield"],
            "animal": ["livestock", "cattle", "beast"]
        }
        
        related_terms = []
        query_words = query.lower().split()
        
        for word in query_words:
            if word in related_map:
                related_terms.extend(related_map[word])
        
        return related_terms
    
    def _create_snippet(self, content: str, query: str, context_lines: int = 2) -> str:
        """Create a snippet around the query match"""
        query_lower = query.lower()
        content_lower = content.lower()
        
        # Find query position
        pos = content_lower.find(query_lower)
        if pos == -1:
            # Return first few lines if no direct match
            lines = content.split('\n')
            return '\n'.join(lines[:context_lines * 2 + 1])
        
        # Find line boundaries around the match
        lines = content.split('\n')
        current_pos = 0
        match_line = 0
        
        for i, line in enumerate(lines):
            if current_pos <= pos < current_pos + len(line):
                match_line = i
                break
            current_pos += len(line) + 1  # +1 for newline
        
        # Calculate snippet boundaries
        start_line = max(0, match_line - context_lines)
        end_line = min(len(lines), match_line + context_lines + 1)
        
        snippet_lines = lines[start_line:end_line]
        
        # Highlight the query in the snippet
        snippet = '\n'.join(snippet_lines)
        try:
            # Simple highlighting
            import re
            highlighted = re.sub(f'({re.escape(query)})', r'**\1**', snippet, flags=re.IGNORECASE)
            return highlighted
        except:
            return snippet
    
    def get_stats(self) -> Dict[str, Any]:
        """Get index statistics"""
        total_files = len(self.files)
        total_size = sum(f["size"] for f in self.files.values())
        
        file_types = {}
        for file_record in self.files.values():
            ext = Path(file_record["name"]).suffix
            file_types[ext] = file_types.get(ext, 0) + 1
        
        return {
            "total_files": total_files,
            "total_size": total_size,
            "average_file_size": total_size / total_files if total_files > 0 else 0,
            "file_types": file_types,
            "index_path": str(self.index_path)
        }

def main():
    """CLI interface for QMD"""
    parser = argparse.ArgumentParser(description="QMD - Query Markdown Search")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Index command
    index_parser = subparsers.add_parser("index", help="Index markdown files")
    index_parser.add_argument("path", help="Directory path to index")
    index_parser.add_argument("--patterns", nargs="+", default=["*.md", "*.txt"], help="File patterns to index")
    index_parser.add_argument("--exclude-dirs", nargs="+", default=[".git", "node_modules"], help="Directories to exclude")
    index_parser.add_argument("--index-path", default="./qmd_index", help="Index storage path")
    
    # Search command
    search_parser = subparsers.add_parser("search", help="Search indexed files")
    search_parser.add_argument("query", help="Search query")
    search_parser.add_argument("--mode", choices=["keyword", "semantic", "hybrid"], default="hybrid", help="Search mode")
    search_parser.add_argument("--path", help="Search in specific path")
    search_parser.add_argument("--fuzzy", action="store_true", help="Enable fuzzy search")
    search_parser.add_argument("--filters", help="JSON filters")
    search_parser.add_argument("--limit", type=int, default=10, help="Result limit")
    search_parser.add_argument("--index-path", default="./qmd_index", help="Index path")
    search_parser.add_argument("--export", choices=["json", "text"], default="text", help="Output format")
    
    # Stats command
    stats_parser = subparsers.add_parser("stats", help="Show index statistics")
    stats_parser.add_argument("--index-path", default="./qmd_index", help="Index path")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    if args.command == "index":
        qmd = QMDSearch(args.index_path)
        indexed_count = qmd.index_directory(args.path, args.patterns, args.exclude_dirs)
        print(f"Successfully indexed {indexed_count} files")
    
    elif args.command == "search":
        qmd = QMDSearch(args.index_path)
        filters = json.loads(args.filters) if args.filters else None
        
        results = qmd.search(
            query=args.query,
            search_mode=args.mode,
            fuzzy=args.fuzzy,
            filters=filters,
            limit=args.limit
        )
        
        if args.export == "json":
            print(json.dumps(results, indent=2))
        else:
            if not results:
                print("No results found.")
            else:
                print(f"Found {len(results)} results for '{args.query}':")
                print("=" * 60)
                
                for i, result in enumerate(results, 1):
                    print(f"\n{i}. {result['title']} ({result['score']:.2f})")
                    print(f"   File: {result['file']}")
                    print(f"   Modified: {result['modified']}")
                    print(f"   Snippet:")
                    print(f"   {result['snippet']}")
                    print("-" * 60)
    
    elif args.command == "stats":
        qmd = QMDSearch(args.index_path)
        stats = qmd.get_stats()
        print("QMD Index Statistics:")
        print(f"Total files: {stats['total_files']}")
        print(f"Total size: {stats['total_size'] / 1024 / 1024:.1f} MB")
        print(f"Average file size: {stats['average_file_size'] / 1024:.1f} KB")
        print(f"File types: {json.dumps(stats['file_types'], indent=2)}")
        print(f"Index path: {stats['index_path']}")

if __name__ == "__main__":
    main()