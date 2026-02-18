---
name: qmd
description: Fast local search engine for markdown files, notes, and documentation. Provides hybrid search combining keyword matching with semantic understanding. Use when you need to search through local markdown files, documentation, or note collections efficiently.
---

# QMD - Query Markdown

QMD is a high-performance search engine specifically designed for markdown files and documentation. It combines traditional keyword search with semantic understanding to provide fast, accurate results from your local markdown collections.

## Features

- **Hybrid Search**: Combines keyword matching with semantic search
- **Lightning Fast**: Optimized for speed with indexing and caching
- **Markdown Aware**: Understands markdown structure and formatting
- **Semantic Understanding**: Finds conceptually related content
- **Local Processing**: No cloud dependencies, fully private
- **Multiple Formats**: Supports markdown, text, and documentation files
- **Advanced Filtering**: Filter by date, tags, folders, and metadata
- **Fuzzy Matching**: Handles typos and variations
- **Contextual Results**: Shows relevant snippets with context
- **Export Options**: Export results in various formats

## Installation

```bash
# Install via pip
pip install qmd-search

# Or install from source
git clone https://github.com/qmd/qmd.git
cd qmd
pip install -e .

# Install dependencies
pip install whoosh nltk scikit-learn markdown beautifulsoup4
```

## Quick Start

### Initialize QMD Index
```bash
# Create index for your markdown collection
qmd init ~/Documents/notes

# Or specify custom index location
qmd init ~/Documents/notes --index-path ~/.qmd/index
```

### Basic Search
```bash
# Search for a term
qmd search "machine learning"

# Search with more context
qmd search "neural network architecture"

# Search in specific directory
qmd search "python tutorial" --path ~/Documents/python-notes
```

### Advanced Search
```bash
# Search with filters
qmd search "API documentation" --tag programming --date-after 2024-01-01

# Fuzzy search (handles typos)
qmd search "recusrion" --fuzzy

# Semantic search (finds related concepts)
qmd search "artificial intelligence" --semantic

# Combine search modes
qmd search "web development" --keyword --semantic --fuzzy
```

## Search Modes

### Keyword Search
```bash
# Exact keyword matching
qmd search "React hooks" --mode keyword

# Boolean operators
qmd search "React AND hooks NOT class" --mode keyword

# Phrase search
qmd search '"React hooks"' --mode keyword
```

### Semantic Search
```bash
# Concept-based search
qmd search "frontend frameworks" --mode semantic

# Find related topics
qmd search "state management" --mode semantic --related 5
```

### Hybrid Search (Default)
```bash
# Combine keyword and semantic
qmd search "component lifecycle" --mode hybrid

# Weight the results
qmd search "data fetching" --mode hybrid --keyword-weight 0.7 --semantic-weight 0.3
```

## Advanced Features

### Indexing Options
```bash
# Update existing index
qmd update ~/Documents/notes

# Rebuild index completely
qmd rebuild ~/Documents/notes

# Index with custom settings
qmd init ~/Documents/notes \
  --exclude-dirs "archive,draft" \
  --include-patterns "*.md,*.txt" \
  --chunk-size 500 \
  --overlap 50
```

### Metadata and Filtering
```bash
# Search by metadata
qmd search "tutorial" --author "John Doe" --category programming

# Date range search
qmd search "React" --date-after 2023-01-01 --date-before 2024-01-01

# File type filtering
qmd search "guide" --file-type md --exclude-drafts
```

### Result Formatting
```bash
# Show more context
qmd search "API" --context 3 --highlight

# Export results
qmd search "tutorial" --export json --output results.json

# Limit results
qmd search "best practices" --limit 20 --offset 10

# Sort options
qmd search "design patterns" --sort relevance --order desc
```

## Configuration

Create a configuration file at `~/.qmd/config.yaml`:

```yaml
indexing:
  default_path: ~/Documents/notes
  chunk_size: 512
  overlap: 50
  exclude_dirs: ["node_modules", ".git", "archive"]
  include_patterns: ["*.md", "*.txt", "*.rst"]
  follow_symlinks: false

search:
  default_mode: hybrid
  default_limit: 10
  context_lines: 2
  highlight_matches: true
  fuzzy_threshold: 0.8
  semantic_model: "all-MiniLM-L6-v2"

semantic_search:
  enabled: true
  model: "sentence-transformers/all-MiniLM-L6-v2"
  similarity_threshold: 0.7
  top_k: 20

keyword_search:
  stemming: true
  stop_words: true
  case_sensitive: false
  use_bm25: true

output:
  format: terminal  # terminal, json, csv, xml
  colorize: true
  show_scores: true
  show_metadata: true
  max_snippet_length: 200

performance:
  cache_size: 1000
  cache_ttl: 3600
  max_workers: 4
  memory_limit: 2GB
```

## Integration with OpenClaw

### As a Search Tool
```python
# OpenClaw skill integration
import subprocess
import json

def search_notes(query, search_mode="hybrid", path=None, limit=10):
    """Search through markdown notes using QMD"""
    cmd = ["qmd", "search", query, "--mode", search_mode, "--limit", str(limit)]
    
    if path:
        cmd.extend(["--path", path])
    
    cmd.extend(["--export", "json"])
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        return json.loads(result.stdout)
    else:
        raise Exception(f"QMD search failed: {result.stderr}")

def find_relevant_documentation(topic, docs_path="~/Documents/docs"):
    """Find relevant documentation for a topic"""
    results = search_notes(topic, search_mode="semantic", path=docs_path, limit=5)
    
    relevant_docs = []
    for result in results:
        doc = {
            "file": result["file"],
            "title": result.get("title", ""),
            "snippet": result["snippet"],
            "score": result["score"],
            "metadata": result.get("metadata", {})
        }
        relevant_docs.append(doc)
    
    return relevant_docs
```

### Documentation Assistant
```python
class DocumentationSkill:
    def __init__(self, docs_path="~/Documents/docs"):
        self.docs_path = docs_path
        self.qmd_configured = self._check_qmd()
    
    def _check_qmd(self):
        """Check if QMD is available"""
        try:
            subprocess.run(["qmd", "--version"], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def answer_from_docs(self, question, context=None):
        """Answer questions using documentation search"""
        if not self.qmd_configured:
            return "QMD is not available. Please install qmd-search."
        
        # Search for relevant documentation
        search_results = self._search_docs(question, limit=10)
        
        if not search_results:
            return "No relevant documentation found."
        
        # Extract and synthesize information
        relevant_info = self._extract_relevant_info(search_results, question)
        
        # Generate answer based on found information
        answer = self._synthesize_answer(relevant_info, question, context)
        
        return {
            "answer": answer,
            "sources": [r["file"] for r in search_results[:3]],
            "confidence": self._calculate_confidence(search_results)
        }
    
    def _search_docs(self, query, limit=10):
        """Search documentation using QMD"""
        try:
            cmd = ["qmd", "search", query, "--mode", "hybrid", "--limit", str(limit), "--export", "json"]
            if self.docs_path:
                cmd.extend(["--path", self.docs_path])
            
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return json.loads(result.stdout)
        except Exception as e:
            print(f"Search error: {e}")
            return []
    
    def _extract_relevant_info(self, search_results, question):
        """Extract most relevant information from search results"""
        relevant_info = []
        
        for result in search_results:
            snippet = result.get("snippet", "")
            score = result.get("score", 0)
            
            # Simple relevance extraction
            if score > 0.3:  # Threshold for relevance
                relevant_info.append({
                    "content": snippet,
                    "score": score,
                    "file": result.get("file", ""),
                    "title": result.get("title", "")
                })
        
        return relevant_info
    
    def _synthesize_answer(self, relevant_info, question, context=None):
        """Synthesize answer from relevant information"""
        if not relevant_info:
            return "I couldn't find relevant information in the documentation."
        
        # Simple synthesis - in practice, this would use more sophisticated NLP
        best_info = relevant_info[0] if relevant_info else None
        
        if best_info:
            answer = f"Based on the documentation: {best_info['content']}"
            if len(relevant_info) > 1:
                answer += f" Additional relevant information found in {len(relevant_info)-1} other sources."
            return answer
        
        return "No specific answer found, but here are the most relevant snippets: " + \
               " ".join([info["content"] for info in relevant_info[:3]])
    
    def _calculate_confidence(self, search_results):
        """Calculate confidence based on search scores"""
        if not search_results:
            return 0.0
        
        # Average score of top results
        scores = [r.get("score", 0) for r in search_results[:3]]
        return sum(scores) / len(scores) if scores else 0.0
```

### Farm Documentation Search
```python
# Cedar Ridge Farm specific implementation
class FarmDocumentationSkill:
    def __init__(self):
        self.farm_docs_path = "./farm_documentation"
        self.qmd_available = self._check_qmd()
    
    def search_farm_procedures(self, query):
        """Search farm procedures and protocols"""
        if not self.qmd_available:
            return self._fallback_search(query)
        
        # Search in farm procedures
        results = self._search_with_qmd(
            query,
            path=self.farm_docs_path,
            filters={"category": "procedures"}
        )
        
        return self._format_procedure_results(results)
    
    def find_crop_information(self, crop_name):
        """Find information about specific crops"""
        search_query = f"{crop_name} planting growing harvest"
        
        results = self._search_with_qmd(
            search_query,
            path=self.farm_docs_path,
            mode="semantic"  # Use semantic search for crop info
        )
        
        return self._format_crop_information(results, crop_name)
    
    def get_equipment_manuals(self, equipment_type):
        """Find equipment manuals and maintenance info"""
        results = self._search_with_qmd(
            equipment_type,
            path=self.farm_docs_path,
            filters={"type": "equipment", "category": "manuals"}
        )
        
        return self._format_equipment_results(results)
    
    def _check_qmd(self):
        """Check if QMD is available"""
        try:
            subprocess.run(["qmd", "--version"], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def _search_with_qmd(self, query, path=None, filters=None, mode="hybrid"):
        """Search using QMD"""
        try:
            cmd = ["qmd", "search", query, "--mode", mode, "--export", "json"]
            
            if path:
                cmd.extend(["--path", path])
            
            if filters:
                for key, value in filters.items():
                    cmd.extend(["--" + key, str(value)])
            
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return json.loads(result.stdout)
        except Exception as e:
            print(f"QMD search error: {e}")
            return []
    
    def _format_procedure_results(self, results):
        """Format procedure search results for farm use"""
        formatted = []
        for result in results:
            formatted.append({
                "procedure": result.get("title", "Unknown Procedure"),
                "description": result.get("snippet", ""),
                "file": result.get("file", ""),
                "relevance": result.get("score", 0),
                "steps": self._extract_steps_from_content(result.get("content", ""))
            })
        return formatted
    
    def _format_crop_information(self, results, crop_name):
        """Format crop information results"""
        formatted = {
            "crop": crop_name,
            "information": [],
            "planting_guides": [],
            "harvest_info": []
        }
        
        for result in results:
            content_lower = result.get("content", "").lower()
            
            if "planting" in content_lower:
                formatted["planting_guides"].append({
                    "guide": result.get("snippet", ""),
                    "file": result.get("file", ""),
                    "score": result.get("score", 0)
                })
            elif "harvest" in content_lower:
                formatted["harvest_info"].append({
                    "info": result.get("snippet", ""),
                    "file": result.get("file", ""),
                    "score": result.get("score", 0)
                })
            else:
                formatted["information"].append({
                    "info": result.get("snippet", ""),
                    "file": result.get("file", ""),
                    "score": result.get("score", 0)
                })
        
        return formatted
    
    def _extract_steps_from_content(self, content):
        """Extract numbered steps from content"""
        # Simple step extraction - look for numbered lists
        import re
        steps = re.findall(r'\d+\.\s+(.+)', content)
        return steps[:5]  # Return first 5 steps
    
    def _fallback_search(self, query):
        """Fallback search when QMD is not available"""
        # Simple file-based search
        import os
        import glob
        
        results = []
        for file_path in glob.glob(f"{self.farm_docs_path}/**/*.md", recursive=True):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if query.lower() in content.lower():
                        # Find snippet around query
                        query_pos = content.lower().find(query.lower())
                        start = max(0, query_pos - 100)
                        end = min(len(content), query_pos + 100)
                        snippet = content[start:end]
                        
                        results.append({
                            "file": file_path,
                            "title": os.path.basename(file_path).replace('.md', ''),
                            "snippet": snippet,
                            "score": 1.0  # Simple binary scoring
                        })
            except Exception as e:
                print(f"Error reading {file_path}: {e}")
        
        return results
```

## Performance Tips

### Indexing Optimization
```bash
# Index large collections efficiently
qmd init ~/large-docs-collection \
  --chunk-size 1024 \
  --overlap 100 \
  --max-workers 8 \
  --memory-limit 4GB

# Update index incrementally
qmd update ~/Documents/notes --incremental
```

### Search Optimization
```bash
# Use caching for repeated searches
qmd search "common query" --cache-ttl 3600

# Limit search scope for faster results
qmd search "React components" --path ~/Documents/react-docs --limit 5

# Use specific search modes for better performance
qmd search "exact match" --mode keyword  # Faster for exact matches
qmd search "related concepts" --mode semantic  # Better for concepts
```

### Memory Management
```bash
# Configure memory usage
export QMD_MEMORY_LIMIT=2GB
export QMD_CACHE_SIZE=500

# Monitor performance
qmd stats --detailed
qmd benchmark --query-file test_queries.txt
```

## Troubleshooting

### Common Issues

1. **Slow indexing**: Increase chunk size or reduce overlap
2. **High memory usage**: Reduce cache size or worker count
3. **Poor search results**: Adjust semantic similarity threshold
4. **Missing files**: Check exclude patterns and file permissions

### Debug Mode
```bash
# Enable debug logging
qmd search "debug query" --debug --verbose

# Check index health
qmd check-index ~/Documents/notes

# Rebuild corrupted index
qmd rebuild ~/Documents/notes --force
```

## When to Use QMD

- **Documentation Search**: Finding information in large documentation sets
- **Note Taking**: Searching through personal or team notes
- **Knowledge Management**: Building searchable knowledge bases
- **Research**: Finding relevant information in research collections
- **Project Documentation**: Searching project docs and READMEs
- **API Documentation**: Finding specific function or method documentation
- **Tutorial Search**: Locating relevant tutorials and guides

## Comparison with Alternatives

- **grep/ripgrep**: Fast text search, no semantic understanding
- **Elasticsearch**: Powerful but heavy, requires setup
- **SQLite FTS**: Good for structured data, limited markdown support
- **Obsidian**: Great for personal notes, not programmatic
- **Zettelkasten**: Good for linking, limited search features

QMD is best when you need fast, intelligent search specifically for markdown content with both keyword and semantic capabilities.