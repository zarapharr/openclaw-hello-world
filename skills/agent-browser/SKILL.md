---
name: agent-browser
description: A fast Rust-based headless browser automation CLI for web scraping, testing, and automation tasks. Use when you need to interact with web pages programmatically, extract data, or automate browser workflows.
---

# Agent Browser

Agent Browser is a high-performance headless browser automation tool built in Rust. It provides fast, reliable web automation capabilities for AI agents that need to interact with web pages, extract data, or perform automated testing.

## Features

- **Headless Browser Automation**: Control web pages without GUI overhead
- **Fast Rust Implementation**: High-performance web scraping and automation
- **JavaScript Execution**: Run JavaScript code on web pages
- **Screenshot Capture**: Take screenshots of web pages
- **Form Interaction**: Fill and submit forms programmatically
- **Data Extraction**: Extract structured data from web pages
- **Cookie Management**: Handle cookies and sessions
- **Custom Headers**: Set custom HTTP headers
- **Wait Conditions**: Wait for elements or conditions before proceeding

## Installation

```bash
# Install via cargo (Rust package manager)
cargo install agent-browser

# Or download pre-built binary
wget https://github.com/thesethrose/agent-browser/releases/latest/download/agent-browser-linux-amd64
chmod +x agent-browser-linux-amd64
sudo mv agent-browser-linux-amd64 /usr/local/bin/agent-browser
```

## Basic Usage

### Navigate to a Page
```bash
agent-browser navigate --url "https://example.com" --wait-for "body"
```

### Extract Page Content
```bash
agent-browser extract --url "https://news.ycombinator.com" --selector ".titleline > a" --attribute "text"
```

### Take Screenshot
```bash
agent-browser screenshot --url "https://example.com" --output "screenshot.png" --full-page
```

### Execute JavaScript
```bash
agent-browser execute --url "https://example.com" --script "document.title"
```

### Fill and Submit Forms
```bash
agent-browser form --url "https://example.com/login" --data "username=user&password=pass" --submit-button "#login-button"
```

## Advanced Examples

### Web Scraping with Pagination
```bash
#!/bin/bash
# Scrape multiple pages of results
for page in {1..5}; do
    agent-browser extract \
        --url "https://example.com/search?page=$page" \
        --selector ".result-item" \
        --attribute "data-id" \
        --output-format json
    sleep 1
done
```

### Automated Testing
```bash
# Test login functionality
agent-browser navigate --url "https://example.com/login"
agent-browser form --data "username=testuser&password=testpass" --submit-button "#login"
agent-browser wait-for --selector ".dashboard" --timeout 5000
agent-browser screenshot --output "login-success.png"
```

### Data Extraction Pipeline
```bash
# Extract structured data from a complex page
agent-browser extract \
    --url "https://example.com/products" \
    --selector ".product-card" \
    --extract-multiple \
    --fields "name:.product-name|text,price:.price|text,image:.product-image|img-src" \
    --output-format csv \
    --output-file "products.csv"
```

## Configuration

Create a configuration file at `~/.agent-browser/config.toml`:

```toml
[browser]
headless = true
timeout = 30000
user_agent = "AgentBrowser/1.0"
window_size = "1920x1080"

[performance]
enable_cache = true
block_images = false
block_stylesheets = false
parallel_requests = 6

[security]
ignore_ssl_errors = false
enable_web_security = true
sandbox = true
```

## Integration with OpenClaw

### As a Tool in Skills
```python
# Example integration in a Python skill
import subprocess
import json

def scrape_webpage(url, selector):
    """Scrape webpage using agent-browser"""
    result = subprocess.run([
        'agent-browser', 'extract',
        '--url', url,
        '--selector', selector,
        '--attribute', 'text',
        '--output-format', 'json'
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        return json.loads(result.stdout)
    else:
        raise Exception(f"Browser automation failed: {result.stderr}")
```

### Common Use Cases

1. **Price Monitoring**: Track product prices across multiple websites
2. **News Aggregation**: Extract headlines and articles from news sites
3. **Form Automation**: Fill out forms for registrations or submissions
4. **Testing**: Automated testing of web applications
5. **Data Collection**: Gather structured data from websites
6. **Screenshot Generation**: Create visual documentation of web pages

## Performance Tips

- Use `--block-images` for faster loading on image-heavy sites
- Enable `--enable-cache` for repeated visits to the same site
- Use `--parallel-requests` to speed up multiple page loads
- Set appropriate `--timeout` values to avoid hanging on slow sites
- Use specific selectors to target only needed elements

## Troubleshooting

### Common Issues

1. **Page not loading**: Check if the site requires JavaScript and increase timeout
2. **Elements not found**: Verify CSS selectors and wait for page load
3. **Memory usage**: Close browser instances after use with `--cleanup`
4. **SSL errors**: Use `--ignore-ssl-errors` for development environments

### Debug Mode
```bash
agent-browser --debug --verbose navigate --url "https://example.com"
```

## Security Considerations

- Always validate and sanitize extracted data
- Be respectful of website terms of service and robots.txt
- Use appropriate delays between requests to avoid rate limiting
- Consider using rotating proxies for large-scale scraping
- Store sensitive configuration (like proxy credentials) securely

## When to Use Agent Browser

- **Web Scraping**: When you need to extract data from websites that require JavaScript
- **Automated Testing**: For testing web applications and user workflows
- **Form Automation**: When you need to fill out and submit web forms
- **Screenshot Generation**: For creating visual documentation or monitoring
- **Data Collection**: For gathering structured data from multiple web sources
- **Browser Automation**: Any task that requires programmatic interaction with web browsers

## Alternatives

- **Playwright**: Full-featured browser automation
- **Puppeteer**: Node.js browser automation
- **Selenium**: Cross-browser automation framework
- **Beautiful Soup**: Python HTML parsing (for static content)

Agent Browser is best when you need a fast, lightweight solution specifically designed for AI agent use cases.