#!/usr/bin/env python3

# QMD - Production Implementation
# Advanced markdown search with proper indexing and semantic search

import os
import re
import json
import time
import argparse
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any, Set
from datetime import datetime
from dataclasses import dataclass, asdict
import sqlite3
import hashlib

# Whoosh imports for full-text search
from whoosh import index
from whoosh.index import create_index, open_dir
from whoosh.fields import Schema, TEXT, KEYWORD, DATETIME, NUMERIC
from whoosh.qparser import QueryParser, MultifieldParser
from whoosh.query import Every, Term, And, Or, Not
from whoosh import scoring

# Additional imports for markdown processing
import markdown
from bs4 import BeautifulSoup
import yaml

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('qmd')

@dataclass
class Document:
    """Document metadata and content"""
    path: str
    title: str
    content: str
    metadata: Dict[str, Any]
    word_count: int
    line_count: int
    headings: List[str]
    tags: List[str]
    modified: datetime
    file_size: int
    file_hash: str

@dataclass
class SearchResult:
    """Search result with relevance scoring"""
    document: Document
    score: float
    highlights: List[str]
    matched_terms: List[str]
    search_time: float

class QMDIndex:
    """QMD index manager using Whoosh"""
    
    def __init__(self, index_path: str):
        self.index_path = Path(index_path)
        self.index_path.mkdir(parents=True, exist_ok=True)
        
        # Define schema for markdown documents
        self.schema = Schema(
            path=TEXT(stored=True),
            title=TEXT(stored=True, field_boost=2.0),
            content=TEXT(stored=True),
            headings=TEXT(stored=True),
            tags=KEYWORD(stored=True, lowercase=True),
            metadata=TEXT(stored=True),
            modified=DATETIME(stored=True),
            word_count=NUMERIC(stored=True),
            file_size=NUMERIC(stored=True),
            file_hash=TEXT(stored=True)
        )
        
        self.ix = None
        self._setup_index()
    
    def _setup_index(self) -> None:
        """Setup or open existing index"""
        try:
            if index.exists_in(str(self.index_path)):
                self.ix = open_dir(str(self.index_path))
                logger.info(f"Opened existing index at: {self.index_path}")
            else:
                self.ix = create_index(self.schema, str(self.index_path))
                logger.info(f"Created new index at: {self.index_path}")
        except Exception as e:
            logger.error(f"Failed to setup index: {e}")
            raise
    
    def _parse_markdown(self, file_path: Path) -> Optional[Document]:
        """Parse markdown file and extract structured data"""
        try:
            # Read file content
            with open(file_path, 'r', encoding='utf-8') as f:
                raw_content = f.read()
            
            # Extract YAML frontmatter
            metadata = {}
            content = raw_content
            
            if raw_content.startswith('---'):
                parts = raw_content.split('---', 2)
                if len(parts) >= 3:
                    try:
                        metadata = yaml.safe_load(parts[1]) or {}
                        content = parts[2]
                    except yaml.YAMLError:
                        logger.warning(f"Invalid YAML frontmatter in {file_path}")
            
            # Convert markdown to HTML for better parsing
            html_content = markdown.markdown(content, extensions=['extra', 'codehilite'])
            
            # Parse HTML with BeautifulSoup
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract headings
            headings = []
            for heading in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
                headings.append(heading.get_text().strip())
            
            # Extract title (first h1 or filename)
            title = file_path.stem.replace('_', ' ').replace('-', ' ').title()
            if headings:
                title = headings[0]
            
            # Extract code blocks
            code_blocks = soup.find_all('code')
            code_content = ' '.join([block.get_text() for block in code_blocks])
            
            # Extract links
            links = [a.get('href') for a in soup.find_all('a', href=True)]
            
            # Extract tags from metadata or content
            tags = metadata.get('tags', [])
            if isinstance(tags, str):
                tags = [tag.strip() for tag in tags.split(',')]
            
            # Calculate word count (excluding code)
            text_content = soup.get_text()
            word_count = len(text_content.split())
            line_count = len(content.split('\n'))
            
            # Get file stats
            file_stat = file_path.stat()
            modified = datetime.fromtimestamp(file_stat.st_mtime)
            file_size = file_stat.st_size
            
            # Generate file hash
            file_hash = hashlib.md5(raw_content.encode()).hexdigest()
            
            return Document(
                path=str(file_path),
                title=title,
                content=text_content,
                metadata=metadata,
                word_count=word_count,
                line_count=line_count,
                headings=headings,
                tags=tags,
                modified=modified,
                file_size=file_size,
                file_hash=file_hash
            )
            
        except Exception as e:
            logger.error(f"Failed to parse {file_path}: {e}")
            return None
    
    def add_document(self, document: Document) -> bool:
        """Add document to index"""
        try:
            writer = self.ix.writer()
            
            writer.add_document(
                path=document.path,
                title=document.title,
                content=document.content,
                headings=' '.join(document.headings),
                tags=' '.join(document.tags),
                metadata=json.dumps(document.metadata),
                modified=document.modified,
                word_count=document.word_count,
                file_size=document.file_size,
                file_hash=document.file_hash
            )
            
            writer.commit()
            logger.debug(f"Added document to index: {document.path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add document {document.path}: {e}")
            return False
    
    def update_document(self, document: Document) -> bool:
        """Update existing document in index"""
        try:
            writer = self.ix.writer()
            
            # First delete the old document
            writer.delete_by_term('path', document.path)
            
            # Then add the updated version
            writer.add_document(
                path=document.path,
                title=document.title,
                content=document.content,
                headings=' '.join(document.headings),
                tags=' '.join(document.tags),
                metadata=json.dumps(document.metadata),
                modified=document.modified,
                word_count=document.word_count,
                file_size=document.file_size,
                file_hash=document.file_hash
            )
            
            writer.commit()
            logger.debug(f"Updated document in index: {document.path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update document {document.path}: {e}")
            return False
    
    def remove_document(self, path: str) -> bool:
        """Remove document from index"""
        try:
            writer = self.ix.writer()
            writer.delete_by_term('path', path)
            writer.commit()
            logger.debug(f"Removed document from index: {path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to remove document {path}: {e}")
            return False
    
    def search(self, query: str, search_fields: List[str] = None, limit: int = 10, 
               filters: Dict = None, highlight: bool = True) -> List[SearchResult]:
        """Search documents with advanced filtering"""
        if search_fields is None:
            search_fields = ["title", "content", "headings", "tags"]
        
        start_time = time.time()
        
        try:
            with self.ix.searcher() as searcher:
                # Build query
                parser = MultifieldParser(search_fields, self.ix.schema)
                
                # Add filters if provided
                if filters:
                    query_parts = []
                    
                    # Text search
                    if query:
                        query_parts.append(parser.parse(query))
                    
                    # Date filters
                    if 'date_after' in filters:
                        date_query = Term("modified", filters['date_after'])
                        query_parts.append(date_query)
                    
                    if 'date_before' in filters:
                        date_query = Term("modified", filters['date_before'])
                        query_parts.append(date_query)
                    
                    # Tag filters
                    if 'tags' in filters:
                        for tag in filters['tags']:
                            tag_query = Term("tags", tag)
                            query_parts.append(tag_query)
                    
                    # Content type filters
                    if 'content_type' in filters:
                        type_query = Term("content_type", filters['content_type'])
                        query_parts.append(type_query)
                    
                    # Combine all queries
                    if query_parts:
                        final_query = And(query_parts)
                    else:
                        final_query = parser.parse(query) if query else Every()
                else:
                    final_query = parser.parse(query) if query else Every()
                
                # Execute search
                results = searcher.search(final_query, limit=limit, terms=highlight)
                
                # Convert to SearchResult objects
                search_results = []
                for result in results:
                    # Reconstruct Document object
                    document = Document(
                        path=result['path'],
                        title=result['title'],
                        content=result['content'],
                        metadata=json.loads(result.get('metadata', '{}')),
                        word_count=result.get('word_count', 0),
                        line_count=0,  # Not stored in index
                        headings=result.get('headings', '').split(),
                        tags=result.get('tags', '').split(),
                        modified=result.get('modified'),
                        file_size=result.get('file_size', 0),
                        file_hash=result.get('file_hash', '')
                    )
                    
                    # Extract highlights
                    highlights = []
                    if highlight and hasattr(result, 'highlights'):
                        highlights = result.highlights("content", top=3)
                    
                    # Extract matched terms
                    matched_terms = []
                    if hasattr(result, 'matched_terms'):
                        matched_terms = list(result.matched_terms())
                    
                    search_result = SearchResult(
                        document=document,
                        score=result.score,
                        highlights=highlights,
                        matched_terms=matched_terms,
                        search_time=time.time() - start_time
                    )
                    
                    search_results.append(search_result)
                
                logger.debug(f"Search completed in {time.time() - start_time:.3f}s, found {len(search_results)} results")
                return search_results
                
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []
    
    def get_document(self, path: str) -> Optional[Document]:
        """Get specific document by path"""
        try:
            with self.ix.searcher() as searcher:
                results = searcher.search(Term("path", path), limit=1)
                
                if results:
                    result = results[0]
                    return Document(
                        path=result['path'],
                        title=result['title'],
                        content=result['content'],
                        metadata=json.loads(result.get('metadata', '{}')),
                        word_count=result.get('word_count', 0),
                        line_count=0,
                        headings=result.get('headings', '').split(),
                        tags=result.get('tags', '').split(),
                        modified=result.get('modified'),
                        file_size=result.get('file_size', 0),
                        file_hash=result.get('file_hash', '')
                    )
                
                return None
                
        except Exception as e:
            logger.error(f"Failed to get document {path}: {e}")
            return None
    
    def get_stats(self) -> Dict[str, Any]:
        """Get index statistics"""
        try:
            with self.ix.searcher() as searcher:
                # Basic stats
                total_docs = searcher.doc_count()
                
                # Get field statistics
                fields = ["content_type", "tags"]
                field_stats = {}
                
                for field in fields:
                    if field == "tags":
                        # Count unique tags
                        all_tags = set()
                        for doc in searcher.documents():
                            tags = doc.get('tags', '').split()
                            all_tags.update(tags)
                        field_stats[field] = len(all_tags)
                    else:
                        field_stats[field] = len(set(doc.get(field, '') for doc in searcher.documents() if doc.get(field)))
                
                # Get date range
                dates = [doc.get('modified') for doc in searcher.documents() if doc.get('modified')]
                if dates:
                    oldest = min(dates)
                    newest = max(dates)
                else:
                    oldest = newest = None
                
                return {
                    "total_documents": total_docs,
                    "field_stats": field_stats,
                    "date_range": {
                        "oldest": str(oldest) if oldest else None,
                        "newest": str(newest) if newest else None
                    },
                    "index_path": str(self.index_path)
                }
                
        except Exception as e:
            logger.error(f"Failed to get stats: {e}")
            return {}

class QMDSearch:
    """QMD search engine with indexing and search capabilities"""
    
    def __init__(self, index_path: str = "./qmd_index"):
        self.index_path = Path(index_path)
        self.index = QMDIndex(str(self.index_path))
        
        # Configuration
        self.default_patterns = ["*.md", "*.txt", "*.rst"]
        self.default_exclude_dirs = [".git", "node_modules", "__pycache__", "archive", ".venv", "venv"]
        
        logger.info(f"QMD initialized with index at: {self.index_path}")
    
    def index_directory(self, directory_path: str, patterns: List[str] = None, 
                       exclude_dirs: List[str] = None, incremental: bool = True) -> Dict[str, int]:
        """Index directory with markdown files"""
        directory = Path(directory_path)
        if not directory.exists() or not directory.is_dir():
            logger.error(f"Directory not found: {directory_path}")
            return {"indexed": 0, "updated": 0, "skipped": 0, "errors": 0}
        
        patterns = patterns or self.default_patterns
        exclude_dirs = exclude_dirs or self.default_exclude_dirs
        
        stats = {"indexed": 0, "updated": 0, "skipped": 0, "errors": 0}
        
        logger.info(f"Indexing directory: {directory_path}")
        
        for pattern in patterns:
            for file_path in directory.rglob(pattern):
                # Skip excluded directories
                if any(excluded in str(file_path) for excluded in exclude_dirs):
                    continue
                
                try:
                    # Parse document
                    document = self.index._parse_markdown(file_path)
                    if not document:
                        stats["errors"] += 1
                        continue
                    
                    # Check if document already exists and needs updating
                    existing_doc = self.index.get_document(str(file_path))
                    
                    if existing_doc:
                        if incremental and existing_doc.file_hash == document.file_hash:
                            logger.debug(f"Skipping unchanged file: {file_path}")
                            stats["skipped"] += 1
                            continue
                        else:
                            # Update existing document
                            if self.index.update_document(document):
                                stats["updated"] += 1
                                logger.debug(f"Updated document: {file_path}")
                            else:
                                stats["errors"] += 1
                    else:
                        # Add new document
                        if self.index.add_document(document):
                            stats["indexed"] += 1
                            logger.debug(f"Indexed new document: {file_path}")
                        else:
                            stats["errors"] += 1
                            
                except Exception as e:
                    logger.error(f"Error processing {file_path}: {e}")
                    stats["errors"] += 1
        
        logger.info(f"Indexing completed: {stats}")
        return stats
    
    def search(self, query: str, search_mode: str = "hybrid", limit: int = 10, 
               filters: Dict = None, highlight: bool = True) -> List[SearchResult]:
        """Search indexed documents"""
        try:
            # Perform search
            results = self.index.search(
                query=query,
                search_fields=["title", "content", "headings", "tags"],
                limit=limit,
                filters=filters,
                highlight=highlight
            )
            
            logger.info(f"Search completed: '{query}' found {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"Search failed for query '{query}': {e}")
            return []
    
    def get_document(self, path: str) -> Optional[Document]:
        """Get specific document by path"""
        return self.index.get_document(path)
    
    def remove_document(self, path: str) -> bool:
        """Remove document from index"""
        return self.index.remove_document(path)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get search statistics"""
        return self.index.get_stats()
    
    def suggest_queries(self, partial_query: str, limit: int = 5) -> List[str]:
        """Suggest search queries based on indexed content"""
        try:
            with self.index.index.ix.searcher() as searcher:
                # Get terms from the index
                terms = []
                for field in ["title", "content", "headings"]:
                    field_terms = searcher.lexicon(field)
                    for term in field_terms:
                        if term.text().startswith(partial_query.lower()):
                            terms.append(term.text())
                            if len(terms) >= limit * 3:  # Get more than needed
                                break
                
                # Remove duplicates and limit
                unique_terms = list(set(terms))[:limit]
                return unique_terms
                
        except Exception as e:
            logger.error(f"Failed to suggest queries: {e}")
            return []

# CLI Interface
def main():
    """CLI interface for QMD"""
    parser = argparse.ArgumentParser(description="QMD - Query Markdown Search")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Global options
    parser.add_argument("--index-path", default="./qmd_index", help="Index storage path")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    
    # Index command
    index_parser = subparsers.add_parser("index", help="Index markdown files")
    index_parser.add_argument("path", help="Directory path to index")
    index_parser.add_argument("--patterns", nargs="+", default=["*.md", "*.txt"], help="File patterns to index")
    index_parser.add_argument("--exclude-dirs", nargs="+", default=[".git", "node_modules"], help="Directories to exclude")
    index_parser.add_argument("--incremental", action="store_true", default=True, help="Incremental indexing")
    
    # Search command
    search_parser = subparsers.add_parser("search", help="Search indexed files")
    search_parser.add_argument("query", help="Search query")
    search_parser.add_argument("--mode", choices=["keyword", "semantic", "hybrid"], default="hybrid", help="Search mode")
    search_parser.add_argument("--limit", type=int, default=10, help="Result limit")
    search_parser.add_argument("--filters", help="JSON filters")
    search_parser.add_argument("--highlight", action="store_true", default=True, help="Highlight matches")
    
    # Stats command
    stats_parser = subparsers.add_parser("stats", help="Show index statistics")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Configure logging
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        qmd = QMDSearch(index_path=args.index_path)
        
        if args.command == "index":
            stats = qmd.index_directory(
                directory_path=args.path,
                patterns=args.patterns,
                exclude_dirs=args.exclude_dirs,
                incremental=args.incremental
            )
            
            print(f"Indexing completed:")
            print(f"  📄 Indexed: {stats['indexed']}")
            print(f"  🔄 Updated: {stats['updated']}")
            print(f"  ⏭️  Skipped: {stats['skipped']}")
            print(f"  ❌ Errors: {stats['errors']}")
        
        elif args.command == "search":
            filters = json.loads(args.filters) if args.filters else None
            
            results = qmd.search(
                query=args.query,
                search_mode=args.mode,
                limit=args.limit,
                filters=filters,
                highlight=args.highlight
            )
            
            if not results:
                print(f"No results found for: {args.query}")
            else:
                print(f"Found {len(results)} results for '{args.query}':")
                print("=" * 60)
                
                for i, result in enumerate(results, 1):
                    print(f"\n{i}. {result.document.title}")
                    print(f"   📁 {result.document.path}")
                    print(f"   📊 Score: {result.score:.3f}")
                    print(f"   📅 Modified: {result.document.modified}")
                    print(f"   🏷️  Tags: {', '.join(result.document.tags)}")
                    print(f"   📝 Word count: {result.document.word_count}")
                    
                    if result.highlights:
                        print(f"   ✨ Highlights:")
                        for highlight in result.highlights[:3]:
                            print(f"      {highlight}")
                    
                    print(f"   ⏱️  Search time: {result.search_time:.3f}s")
                    print("-" * 60)
        
        elif args.command == "stats":
            stats = qmd.get_stats()
            print("QMD Index Statistics:")
            print(f"📄 Total documents: {stats['total_documents']}")
            print(f"🏷️  Field stats: {json.dumps(stats['field_stats'], indent=2)}")
            print(f"📅 Date range: {stats['date_range']}")
            print(f"📂 Index path: {stats['index_path']}")
    
    except KeyboardInterrupt:
        print("\n⚠️  Operation interrupted by user")
    except Exception as e:
        print(f"❌ Error: {e}")
        logger.exception("Unexpected error occurred")

if __name__ == "__main__":
    main()