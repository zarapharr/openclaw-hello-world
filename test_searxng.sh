#!/bin/bash

# SearXNG Test Script
# Tests the local SearXNG instance with various search queries

echo "🧪 Testing SearXNG Search Functionality"
echo "======================================"

# Test 1: Basic search
echo "Test 1: Basic search for 'raspberry pi'"
curl -s "http://localhost:8080/search?q=raspberry+pi" | grep -q "raspberry" && echo "✅ Basic search working" || echo "❌ Basic search failed"

# Test 2: Search with specific engines
echo "Test 2: Search using Google, Bing, DuckDuckGo engines"
curl -s "http://localhost:8080/search?q=farm+equipment&engines=google%2Cbing%2Cduckduckgo" | grep -q "farm" && echo "✅ Multi-engine search working" || echo "❌ Multi-engine search failed"

# Test 3: Check container health
echo "Test 3: Container health check"
sudo docker ps | grep -q "searxng" && echo "✅ Container running" || echo "❌ Container not running"

# Test 4: Check service availability
echo "Test 4: Service availability"
curl -s "http://localhost:8080" | grep -q "SearXNG" && echo "✅ Web interface accessible" || echo "❌ Web interface not accessible"

echo ""
echo "🎯 SearXNG is running at: http://localhost:8080"
echo "📊 Configuration file: /home/epharr/.openclaw/workspace/searxng-settings.yml"
echo "🐳 Docker Compose file: /home/epharr/.openclaw/workspace/docker-compose.yml"
echo ""
echo "Available search engines: Google, Bing, DuckDuckGo"
echo "Usage examples:"
echo "  Web: http://localhost:8080/search?q=your+query"
echo "  CLI: curl \"http://localhost:8080/search?q=farm+equipment\""