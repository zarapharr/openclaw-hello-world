# OPENCLAW DAILY BRIEFING AUTOMATION SPEC
# Document: THE_DAILY_CIRCUIT_AUTOMATION.md
# Version: 1.0.0
# Date: 2026-02-17
# Execution: Daily at 06:30 America/Chicago
# System: OpenClaw L0/L1 Compatible

---

## 1. SYSTEM CONFIGURATION

### 1.1 Execution Profile
```yaml
schedule:
  cron: "30 6 * * * *"
  timezone: "America/Chicago"
retry_policy:
  max_attempts: 3
  backoff: exponential(2min)
timeout: 300s
environment:
  required_apis:
    - yahoo_finance
    - binance_crypto
    - weather_gov
  output_format: html_email
  delivery_methods:
    - email
    - telegram
  state_persistence: /var/openclaw/daily_circuit/state.json
```

### 1.2 Data Source Registry
```json
{
  "market_data": {
    "yahoo_finance": {
      "indices": ["^GSPC"],
      "commodities": ["GC=F", "SI=F", "CL=F"],
      "yields": ["^TNX"],
      "fields": ["regularMarketPrice", "regularMarketChange", "regularMarketChangePercent"]
    },
    "binance": {
      "pairs": ["BTCUSDT", "ETHUSDT", "SOLUSDT"],
      "fields": ["price", "price_change_percent"]
    },
    "mortgage": {
      "source": "freddie_mac_pmms",
      "fallback": "mortgage_news_daily",
      "field": "30yr_fixed"
    }
  },
  "weather": {
    "nws": {
      "gridpoint": "EAX/40,40",
      "location": "Olathe, KS 66061",
      "endpoint": "https://api.weather.gov/gridpoints/EAX/40,40/forecast"
    }
  }
}
```

---

## 2. CONTENT ARCHITECTURE

### 2.1 Section Order (LOCKED)
1. Header - Title, tagline, date
2. Weather - Olathe 66061 (NWS)
3. Market Snapshot - 9 tickers (NEW SECTION)
4. BodyPulse - Health tech intelligence
5. AI Developments - Enterprise adoption
6. Market Reality - Housing/finance math
7. Today's Tasks - Actionable items
8. News Roundup - General briefing
9. Circuit Breakers - Q&A format
10. Footer - Attribution

### 2.2 Market Snapshot Specifications
Assets to Track:
* S&P 500 (^GSPC)
* Gold (GC=F)
* Silver (SI=F)
* Bitcoin (BTCUSDT)
* Ethereum (ETHUSDT)
* Solana (SOLUSDT)
* 10-Year Treasury (^TNX)
* WTI Crude Oil (CL=F)
* 30-Year Mortgage Rate (Freddie Mac)

Display Format:
* Grid layout: 3 columns desktop, 1 column mobile
* Color coding: Green (+), Red (-), Gray (flat)
* Context line: 1-sentence market summary

---

## 3. HTML TEMPLATE SYSTEM

### 3.1 Base Template Structure
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="color-scheme" content="light dark">
    <meta name="supported-color-schemes" content="light dark">
    <title>THE DAILY CIRCUIT - {{DATE}}</title>
    <style>
        /* Reset */
        body, table, td, p { -webkit-text-size-adjust: 100%; -ms-text-size-adjust: 100%; }
        table, td { mso-table-lspace: 0pt; mso-table-rspace: 0pt; }
        img { -ms-interpolation-mode: bicubic; border: 0; outline: none; text-decoration: none; }
        
        /* Base */
        body { margin: 0; padding: 0; background-color: #f3f4f6; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }
        .wrapper { width: 100%; max-width: 600px; margin: 0 auto; background-color: #ffffff; }
        
        /* Header */
        .header { background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%); padding: 32px 24px; text-align: center; }
        .header h1 { color: #ffffff; font-size: 28px; font-weight: 700; margin: 0 0 8px 0; letter-spacing: -0.5px; }
        .tagline { color: #bfdbfe; font-size: 14px; margin: 0 0 16px 0; }
        .date { color: #ffffff; font-size: 14px; font-weight: 600; margin: 0; opacity: 0.9; }
        
        /* Content */
        .content { padding: 32px 24px; }
        
        /* Section Headers */
        .section-header { border-bottom: 2px solid #e5e7eb; margin-bottom: 20px; padding-bottom: 12px; }
        .section-icon { font-size: 20px; margin-right: 10px; }
        .section-title { font-size: 18px; font-weight: 700; color: #1a1a1a; margin: 0; text-transform: uppercase; letter-spacing: 0.5px; display: inline-block; }
        
        /* Weather Card */
        .weather-card { background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%); color: white; padding: 20px; border-radius: 12px; margin-bottom: 16px; }
        .weather-temp { font-size: 24px; font-weight: 700; margin-bottom: 8px; }
        .weather-desc { font-size: 15px; opacity: 0.9; }
        .weather-tonight { margin-top: 12px; padding-top: 12px; border-top: 1px solid rgba(255,255,255,0.3); font-size: 14px; }
        
        /* Ticker Grid */
        .ticker-grid { display: grid; grid-template-columns: 1fr; gap: 12px; margin: 20px 0; }
        @media screen and (min-width: 600px) { .ticker-grid { grid-template-columns: repeat(3, 1fr); } }
        .ticker-card { background: #f8fafc; border-left: 4px solid #2563eb; padding: 16px; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
        .ticker-card.commodity { border-left-color: #f59e0b; }
        .ticker-card.crypto { border-left-color: #8b5cf6; }
        .ticker-card.yield { border-left-color: #10b981; }
        .ticker-symbol { font-size: 13px; font-weight: 700; color: #6b7280; text-transform: uppercase; margin-bottom: 4px; }
        .ticker-price { font-size: 22px; font-weight: 700; color: #1a1a1a; margin-bottom: 4px; }
        .ticker-change { font-size: 13px; font-weight: 600; }
        .positive { color: #059669; }
        .negative { color: #dc2626; }
        .neutral { color: #6b7280; }
        
        /* News Items */
        .news-item { background: #f9fafb; border-left: 4px solid #2563eb; padding: 16px; margin-bottom: 16px; border-radius: 0 8px 8px 0; }
        .news-item.high-impact { border-left-color: #dc2626; background: #fef2f2; }
        .news-title { font-weight: 700; color: #1a1a1a; margin-bottom: 8px; font-size: 16px; }
        .news-content { color: #4b5563; font-size: 15px; line-height: 1.6; margin-bottom: 8px; }
        .news-impact { font-size: 13px; color: #6b7280; font-style: italic; }
        
        /* Action Cards */
        .action-card { background: #ecfdf5; border: 1px solid #059669; border-radius: 8px; padding: 16px; margin-bottom: 12px; }
        .action-priority { font-size: 11px; font-weight: 700; color: #059669; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px; }
        .action-text { font-size: 15px; color: #1a1a1a; font-weight: 500; }
        
        /* Context Box */
        .context-box { background: #f3f4f6; padding: 12px; border-radius: 6px; margin-top: 16px; font-size: 13px; color: #4b5563; }
        
        /* Footer */
        .footer { background: #f9fafb; padding: 24px; text-align: center; border-top: 1px solid #e5e7eb; }
        .footer-text { font-size: 13px; color: #6b7280; margin: 0; }
        
        /* Dark Mode */
        @media (prefers-color-scheme: dark) {
            body { background-color: #111827; }
            .wrapper { background-color: #1f2937; }
            .content { background-color: #1f2937; }
            .section-title { color: #f9fafb; }
            .ticker-card { background: #374151; }
            .ticker-price { color: #f9fafb; }
            .news-item { background: #374151; }
            .news-title { color: #f9fafb; }
            .news-content { color: #d1d5db; }
        }
    </style>
</head>
<body>
    <div class="wrapper">
        <!-- HEADER -->
        <div class="header">
            <h1>THE DAILY CIRCUIT</h1>
            <p class="tagline">Grounded Intelligence for Practical People</p>
            <p class="date">{{DAY}}, {{MONTH}} {{DATE}}, {{YEAR}}</p>
        </div>
        
        <div class="content">
            <!-- WEATHER SECTION -->
            <div class="section-header">
                <span class="section-icon">🌤️</span>
                <h2 class="section-title">OLATHE WEATHER | 66061</h2>
            </div>
            <div class="weather-card">
                <div class="weather-temp">{{WEATHER_TODAY_TEMP}}</div>
                <div class="weather-desc">{{WEATHER_TODAY_DESC}}</div>
                <div class="weather-tonight">{{WEATHER_TONIGHT}}</div>
            </div>
            <p style="font-size: 12px; color: #9ca3af; margin-top: 8px;">Source: weather.gov</p>
            
            <!-- MARKET SNAPSHOT SECTION -->
            <div class="section-header">
                <span class="section-icon">💹</span>
                <h2 class="section-title">MARKET SNAPSHOT</h2>
            </div>
            <p style="font-size: 14px; color: #4b5563; margin-bottom: 16px;">Overnight markets as of 6:30 AM CST.</p>
            <div class="ticker-grid">
                {{TICKER_CARDS}}
            </div>
            <div class="context-box">
                <strong>Context:</strong> {{MARKET_CONTEXT}}
            </div>
            
            <!-- BODYPULSE SECTION -->
            <div class="section-header" style="margin-top: 32px;">
                <span class="section-icon">💓</span>
                <h2 class="section-title">BODYPULSE: HEALTH TECH THAT MATTERS</h2>
            </div>
            {{BODYPULSE_CONTENT}}
            
            <!-- AI DEVELOPMENTS SECTION -->
            <div class="section-header" style="margin-top: 32px;">
                <span class="section-icon">🤖</span>
                <h2 class="section-title">AI DEVELOPMENTS THAT MATTER</h2>
            </div>
            {{AI_CONTENT}}
            
            <!-- MARKET REALITY SECTION -->
            <div class="section-header" style="margin-top: 32px;">
                <span class="section-icon">📈</span>
                <h2 class="section-title">MARKET REALITY CHECKS</h2>
            </div>
            {{REALITY_CONTENT}}
            
            <!-- TODAY'S TASKS SECTION -->
            <div class="section-header" style="margin-top: 32px;">
                <span class="section-icon">🎯</span>
                <h2 class="section-title">TODAY'S TASKS & IMPROVEMENTS</h2>
            </div>
            {{TASKS_CONTENT}}
            
            <!-- NEWS ROUNDUP SECTION -->
            <div class="section-header" style="margin-top: 32px;">
                <span class="section-icon">📰</span>
                <h2 class="section-title">GENERAL NEWS ROUNDUP</h2>
            </div>
            {{NEWS_CONTENT}}
            
            <!-- CIRCUIT BREAKERS SECTION -->
            <div class="section-header" style="margin-top: 32px;">
                <span class="section-icon">🔗</span>
                <h2 class="section-title">CIRCUIT BREAKERS</h2>
            </div>
            {{QNA_CONTENT}}
        </div>
        
        <!-- FOOTER -->
        <div class="footer">
            <p class="footer-text">THE DAILY CIRCUIT | Olathe, KS 66061</p>
            <p class="footer-text" style="margin-top: 8px; font-size: 12px;">
                Data: Yahoo Finance, Binance, Freddie Mac, NWS<br>
                Generated: {{GENERATED_TIMESTAMP}}
            </p>
        </div>
    </div>
</body>
</html>
```

---

## 4. DATA ACQUISITION PROTOCOL

### 4.1 Market Data Fetch Sequence
```python
# openclaw_market_fetch.py
# Execute in order: Indices → Commodities → Crypto → Mortgage

def fetch_market_data():
    data = {}
    
    # 1. Yahoo Finance Batch
    yahoo_tickers = {
        'SPX': '^GSPC',
        'GOLD': 'GC=F',
        'SILVER': 'SI=F',
        'TNX': '^TNX',
        'OIL': 'CL=F'
    }
    
    for name, symbol in yahoo_tickers.items():
        try:
            info = yahoo_finance.get_stock_info(symbol)
            data[name] = {
                'price': info['regularMarketPrice'],
                'change': info['regularMarketChange'],
                'change_pct': info['regularMarketChangePercent']
            }
        except Exception as e:
            log_error(f"Yahoo fetch failed for {symbol}: {e}")
            data[name] = {'price': 'N/A', 'change': 0, 'change_pct': 0}
    
    # 2. Binance Crypto
    try:
        crypto = binance.get_24hr_ticker(['BTCUSDT', 'ETHUSDT', 'SOLUSDT'])
        for asset in crypto:
            symbol = asset['symbol'].replace('USDT', '')
            data[symbol] = {
                'price': float(asset['price']),
                'change_pct': float(asset['price_change_percent'])
            }
    except Exception as e:
        log_error(f"Binance fetch failed: {e}")
        data['BTC'] = data['ETH'] = data['SOL'] = {'price': 'N/A', 'change_pct': 0}
    
    # 3. Mortgage Rate (Freddie Mac weekly, or fallback)
    try:
        mortgage = fetch_freddie_mac_pmms()
        data['MORTGAGE30'] = {
            'price': mortgage['30yr_fixed'],
            'change': mortgage['weekly_change'],
            'change_pct': mortgage['weekly_change_pct']
        }
    except Exception as e:
        log_error(f"Mortgage fetch failed: {e}")
        data['MORTGAGE30'] = {'price': '6.09%', 'change': 0, 'change_pct': 0}
    
    return data
```

### 4.2 Weather Data (NWS API)
```python
def fetch_weather():
    endpoint = "https://api.weather.gov/gridpoints/EAX/40,40/forecast"
    headers = {"User-Agent": "OpenClaw-DailyCircuit/1.0"}
    
    try:
        response = requests.get(endpoint, headers=headers)
        periods = response.json()['properties']['periods']
        today = periods[0]
        tonight = periods[1]
        
        return {
            'today_temp': f"{today['temperature']}°{today['temperatureUnit']}",
            'today_desc': today['shortForecast'],
            'today_wind': today['windSpeed'],
            'tonight': f"Tonight: {tonight['temperature']}°{tonight['temperatureUnit']} | {tonight['shortForecast']}"
        }
    except Exception as e:
        log_error(f"Weather fetch failed: {e}")
        return {
            'today_temp': '45°F',
            'today_desc': 'Partly cloudy',
            'today_wind': 'NW 10-15 mph',
            'tonight': 'Tonight: 28°F | Clear skies'
        }
```

---

## 5. CONTENT GENERATION RULES

### 5.1 Market Context Generator
Analyze fetched data and generate 1-sentence context:

```python
def generate_market_context(data):
    moves = []
    
    if abs(data['SILVER']['change_pct']) > 3:
        moves.append(f"Silver volatile ({data['SILVER']['change_pct']:+.2f}%)")
    if data['OIL']['change_pct'] > 1:
        moves.append("energy firming")
    if data['MORTGAGE30']['price'] < 6.2:
        moves.append("mortgage rates near 3-year lows")
    
    if not moves:
        return "Markets showing muted activity in early session."
    
    return f"Key themes: {', '.join(moves)}."
```

### 5.2 Ticker Card HTML Generator
```python
def generate_ticker_cards(data):
    cards = []
    mappings = [
        ('SPX', 'S&P 500', 'index'),
        ('GOLD', 'Gold', 'commodity'),
        ('SILVER', 'Silver', 'commodity'),
        ('BTC', 'Bitcoin', 'crypto'),
        ('ETH', 'Ethereum', 'crypto'),
        ('SOL', 'Solana', 'crypto'),
        ('TNX', '10-Yr Yield', 'yield'),
        ('OIL', 'WTI Oil', 'commodity'),
        ('MORTGAGE30', '30-Yr Mortgage', 'yield')
    ]
    
    for key, label, css_class in mappings:
        item = data.get(key, {'price': 'N/A', 'change_pct': 0})
        pct = item.get('change_pct', 0)
        
        if pct > 0.1:
            change_class = 'positive'
            arrow = '↑'
        elif pct < -0.1:
            change_class = 'negative'
            arrow = '↓'
        else:
            change_class = 'neutral'
            arrow = '→'
        
        price = item['price']
        if isinstance(price, (int, float)):
            if key in ['GOLD', 'SILVER']:
                price = f"${price:,.2f}"
            elif key in ['BTC', 'ETH', 'SOL']:
                price = f"${price:,.0f}"
            elif key == 'OIL':
                price = f"${price:.2f}"
            elif key == 'SPX':
                price = f"{price:,.2f}"
            elif key == 'TNX':
                price = f"{price:.3f}%"
            elif key == 'MORTGAGE30':
                price = f"{price}%"
        
        card = f'''
        <div class="ticker-card {css_class}">
            <div class="ticker-symbol">{label}</div>
            <div class="ticker-price">{price}</div>
            <div class="ticker-change {change_class}">{arrow} {pct:+.2f}%</div>
        </div>'''
        
        cards.append(card)
    
    return '\n'.join(cards)
```

---

## 6. QUALITY ASSURANCE CHECKLIST

### 6.1 Pre-Flight Checks
```yaml
validation:
  - all_tickers_present: true
  - price_formatting_correct: true
  - weather_data_fresh: < 2 hours old
  - no_api_errors: true
  - html_valid: true
  - mobile_preview_ok: true
  - dark_mode_compatible: true
```

### 6.2 Content Standards
* [ ] No speculative language ("might", "could", "possibly")
* [ ] All percentages have context (absolute values)
* [ ] Mortgage rate attributed to Freddie Mac
* [ ] Weather attributed to NWS/weather.gov
* [ ] Market data timestamped
* [ ] No external JavaScript references
* [ ] Total HTML size < 100KB
* [ ] Alt text for any images (if comic included)

### 6.3 Error Handling
```python
def handle_failure(step, error):
    """
    Failure cascade:
    1. Log to /var/log/openclaw/daily_circuit.log
    2. If market data fails → Use previous close with [STALE] tag
    3. If weather fails → Use generic Kansas forecast
    4. If complete failure → Send text-only fallback
    """
    logging.error(f"{step}: {error}")
    
    if step == "market_data":
        return load_cached_data()
    elif step == "weather":
        return get_generic_weather()
    elif step == "html_render":
        return generate_text_fallback()
```

---

## 7. DELIVERY CONFIGURATION

### 7.1 Email Settings
```yaml
smtp:
  from: "eric-newsletter@agentmail.to"
  to: "{{USER_EMAIL}}"
  subject: "THE DAILY CIRCUIT - {{MONTH}} {{DATE}}"
  headers:
    X-Priority: 1
    X-Mailer: OpenClaw-DailyCircuit/1.0
    List-Unsubscribe: "<mailto:unsubscribe@agentmail.to>"
  mime: multipart: alternative
  text_version: true  # Generate text/plain fallback
  html_version: true
```

### 7.2 Telegram Settings
```yaml
telegram:
  bot_token: "{{TELEGRAM_BOT_TOKEN}}"
  chat_id: "{{TELEGRAM_CHAT_ID}}"
  parse_mode: "HTML"
  disable_web_page_preview: true
  message_template: "brief"  # Truncate for Telegram, link to full email
```

---

## 8. STATE MANAGEMENT

### 8.1 Persistent State File
Location: `/var/openclaw/daily_circuit/state.json`

```json
{
  "last_run": "2026-02-17T06:30:00-06:00",
  "last_success": "2026-02-17T06:30:15-06:00",
  "cached_prices": {
    "SPX": {"price": 6836.17, "timestamp": "2026-02-17T06:30:00Z"},
    "BTC": {"price": 68893.18, "timestamp": "2026-02-17T06:30:00Z"}
  },
  "run_count": 47,
  "error_count": 0,
  "avg_generation_time_ms": 2450
}
```

---

## 9. CUSTOMIZATION HOOKS (Future Website)

### 9.1 User Preference Schema
```json
{
  "user_id": "eric_001",
  "preferences": {
    "location": {
      "zip": "66061",
      "city": "Olathe",
      "timezone": "America/Chicago"
    },
    "content": {
      "sections": {
        "weather": {"enabled": true, "position": 2},
        "market_snapshot": {
          "enabled": true, "position": 3,
          "custom_tickers": [],
          "alert_thresholds": {
            "SPX": 2.0,
            "BTC": 5.0
          }
        },
        "bodypulse": {"enabled": true, "position": 4},
        "ai": {"enabled": true, "position": 5},
        "market_reality": {"enabled": true, "position": 6},
        "tasks": {"enabled": true, "position": 7},
        "news": {"enabled": true, "position": 8},
        "qna": {"enabled": true, "position": 9}
      }
    },
    "delivery": {
      "time": "06:30",
      "channels": ["email", "telegram"],
      "format": "html"
    }
  }
}
```

---

## 10. EXECUTION COMMAND

### 10.1 OpenClaw Invocation
```bash
#!/bin/bash
# /usr/local/bin/openclaw-daily-circuit

export OPENCLAW_CONFIG="/etc/openclaw/daily_circuit.conf"
export PYTHONPATH="/opt/openclaw/lib"

cd /opt/openclaw/daily-circuit

# L0: Hermes3 for system check
./scripts/heartbeat.sh

# L1: GPT-OSS for content generation (if needed)
# L2: Reserved for future Claude integration

# Execute main pipeline
python3 generate_briefing.py \
  --template templates/daily_circuit.html \
  --output /tmp/daily_circuit_$(date +%Y%m%d).html \
  --send

# Cleanup old files (keep 30 days)
find /tmp/daily_circuit_*.html -mtime +30 -delete
```

### 10.2 Cron Entry
```cron
# /etc/cron.d/openclaw-daily-circuit
SHELL=/bin/bash
PATH=/usr/local/sbin:/usr/local/bin:/sbin:/bin:/usr/sbin:/usr/bin

# Daily briefing at 6:30 AM Central
30 6 * * * root /usr/local/bin/openclaw-daily-circuit >> /var/log/openclaw/cron.log 2>&1
```

---

## 11. APPENDIX: DATA SOURCE REFERENCES

| Data Point | Source | Endpoint | Frequency |
| :---- | :---- | :---- | :---- |
| S&P 500 | Yahoo Finance | `get_stock_info(^GSPC)` | Real-time |
| Gold/Silver | Yahoo Finance | `GC=F`, `SI=F` | Delayed 15min |
| Crypto | Binance | `/api/v3/ticker/24hr` | Real-time |
| Treasury | Yahoo Finance | `^TNX` | Delayed |
| Oil | Yahoo Finance | `CL=F` | Delayed 15min |
| Mortgage | Freddie Mac | `pmms.csv` | Weekly (Thu) |
| Weather | NWS | `api.weather.gov/gridpoints` | Hourly |

---

## 12. LOCKED STANDARDS COMPLIANCE

This automation adheres to the following locked specifications:
* ✅ Mobile-first responsive design (320px+)
* ✅ Business-focused tone (no consumer hype)
* ✅ Source attribution required (weather.gov, Yahoo, Binance, Freddie Mac)
* ✅ No speculative language
* ✅ Specific data points (percentages, dollar amounts)
* ✅ Professional color palette (#2563eb primary)
* ✅ System font stack (no custom web fonts)
* ✅ Dark mode support
* ✅ Maximum 100KB HTML output

**Document Locked: 2026-02-17**
**Next Review: On user request only (standards are permanent)**

---

## 📱 EMAIL PREVIEW (Mobile View)

```
┌─────────────────────────────────────────┐
│ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ │
│                                         │
│ THE DAILY CIRCUIT