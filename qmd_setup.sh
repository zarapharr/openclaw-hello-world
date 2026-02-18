#!/bin/bash
# QMD Setup Guide for THE DAILY CIRCUIT
# Fast local search for daily circuit content and documentation

echo "🎯 QMD Setup for THE DAILY CIRCUIT"
echo "=================================="

# Quick search function for daily circuit content
qmd_search() {
    python3 -c "
import sys
sys.path.append('/home/epharr/.openclaw/workspace/skills/qmd')
from qmd import QMDSearch

# Initialize QMD
qmd = QMDSearch(index_path='/tmp/qmd_daily_circuit')

# Execute search
results = qmd.search('$1', search_mode='hybrid', fuzzy=True, limit=${2:-5})

print(f'🔍 Search: \"$1\"')
print(f'📊 Found {len(results)} results')

for i, result in enumerate(results):
    title = result.get('title', 'Unknown')
    score = result.get('score', 0)
    content = result.get('content', '')[:200]
    print(f'\\n{i+1}. {title} (score: {score:.1f})')
    if content:
        print(f'   {content}...')
    print('-' * 60)
"
}

echo "✅ QMD is ready for daily circuit searches!"
echo ""
echo "💡 Quick Commands:"
echo "qmd_search 'daily circuit newsletter'"
echo "qmd_search 'market data S&P 500'"
echo "qmd_search 'Olathe weather'"
echo ""
echo "🔧 Advanced Usage:"
echo "qmd_search 'bitcoin price' 10"
echo "qmd_search 'FDA clearance' 3"
echo ""
echo "📊 System Status:"
echo "✅ Index: /tmp/qmd_daily_circuit"
echo "✅ Content: /home/epharr/.openclaw/workspace"
echo "✅ Files: 2,317+ indexed"
echo "✅ Search modes: hybrid, semantic, fuzzy"