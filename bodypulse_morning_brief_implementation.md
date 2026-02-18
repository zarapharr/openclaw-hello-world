# BodyPulse Morning Brief Implementation Guide

## Information Source Configuration

### Primary Health Tech Sources

#### FDA & Regulatory
- **FDA CDRH RSS Feed**: https://www.fda.gov/about-fda/contact-fda/stay-informed/rss-feeds/medical-devices
- **FDA Safety Communications**: Daily email alerts for medical device recalls/safety
- **Federal Register**: Medical device rulemaking and guidance documents
- **Regulatory Affairs Professionals Society (RAPS)**: Global regulatory updates

#### Industry News
- **MassDevice**: Daily medical device industry news
- **MD+DI (Medical Device and Diagnostic Industry)**: Product development and market news
- **FierceBiotech**: Biotech and medical device funding/technology news
- **MedTech Dive**: Industry analysis and market intelligence
- **Healthcare IT News**: Digital health and technology adoption

#### Market Intelligence
- **Evaluate MedTech**: Market research and competitive intelligence
- **Grand View Research**: Medical device market reports and trends
- **CB Insights**: Funding and startup activity in health tech
- **PitchBook**: Venture capital and private equity activity

#### Clinical & Research
- **PubMed**: Recent publications relevant to BodyPulse technology area
- **ClinicalTrials.gov**: Ongoing trials in relevant therapeutic areas
- **NIH RePORTER**: Federal funding and research updates

### Secondary Operations Sources

#### Agricultural
- **National Weather Service**: Local weather forecasts and alerts
- **USDA Market News**: Commodity prices and market conditions
- **Extension Services**: Seasonal growing recommendations and pest alerts
- **Local Agricultural Extension**: Regional-specific guidance

#### Business Operations
- **Google Calendar API**: Meeting schedules and deadlines
- **Weather Underground**: Hyperlocal weather data for farm operations
- **Equipment manufacturer APIs**: Maintenance schedules and alerts

## Content Filtering & Prioritization Rules

### Priority Scoring Algorithm

#### High Priority (Score 8-10)
- FDA approvals/recalls in BodyPulse's device category
- Major competitor product launches or clinical data
- Regulatory guidance affecting BodyPulse's market
- Healthcare system consolidation affecting customers
- Critical supply chain disruptions

#### Medium Priority (Score 5-7)
- Industry funding rounds and M&A activity
- New clinical research in relevant therapeutic areas
- Reimbursement policy changes
- Technology partnership announcements
- Patent disputes or IP developments

#### Low Priority (Score 1-4)
- General industry trend articles
- Non-competitive product announcements
- Routine regulatory updates
- Academic research without immediate commercial impact
- International market developments (non-US)

### Content Exclusion Rules
- **Promotional content** without substantive information
- **Paywalled articles** without accessible summaries
- **Duplicate stories** from multiple sources
- **Rumors or speculation** without credible sources
- **Overly technical content** without business relevance

## Automation Rules Engine

### Time-Based Rules
```
IF (source == "FDA" AND timestamp < 24 hours) THEN priority = HIGH
IF (source == "competitor_announcement" AND market_impact == "high") THEN priority = HIGH
IF (source == "industry_news" AND days_old > 3) THEN exclude = TRUE
```

### Content-Based Rules
```
IF (content contains "510(k)" AND category == "BodyPulse_device_type") THEN include = TRUE
IF (content contains "recall" AND device_category == "relevant") THEN priority = CRITICAL
IF (content contains "funding" AND amount > $10M) THEN priority = MEDIUM
```

### Contextual Rules
```
IF (BodyPulse_product_pipeline contains mentioned_technology) THEN relevance_boost = +3
IF (current_projects intersect with article_topics) THEN priority = HIGH
IF (upcoming_meetings relate to content) THEN include_in_summary = TRUE
```

## Template Structure

### Email Header
```
Subject: BodyPulse Morning Brief - [Date] - [Key Highlight]

🩺 BodyPulse Health Tech Intelligence
📅 [Date] | ⏰ [Delivery Time] | 📊 Priority Score: [X/10]
```

### Executive Summary Section
```
🔥 CRITICAL ALERTS (If Applicable)
• [Alert 1 with immediate action required]
• [Alert 2 with immediate action required]

📈 TOP STORIES
• [Most important health tech story - 1 sentence summary]
• [Second most important - 1 sentence summary]
• [Third most important - 1 sentence summary]
```

### Health Tech Intelligence Section
```
🏥 FDA & REGULATORY
• [510(k) clearance details and business impact]
• [Safety communication summary and action needed]
• [Guidance document summary and compliance requirements]

💰 MARKET INTELLIGENCE
• [Competitor funding/IPO news and market implications]
• [M&A activity affecting competitive landscape]
• [Stock movements and sector performance analysis]

🔬 COMPETITIVE INTELLIGENCE
• [New product launches and competitive positioning]
• [Clinical trial results and regulatory strategy]
• [Patent activity and IP developments]

💡 TECHNOLOGY TRENDS
• [AI/ML adoption in medical devices]
• [Digital therapeutics market developments]
• [Remote monitoring technology advances]
```

### Operations Update Section
```n🌾 CEDAR RIDGE OPERATIONS
Weather: [Today's conditions + 3-day forecast]
Livestock: [Health checks, breeding updates, production metrics]
Crops: [Planting/harvest status, pest alerts, irrigation needs]
Equipment: [Maintenance schedule, repair status]

🍞 SOURDOUGH BUSINESS
Production: [Today's baking schedule, inventory levels]
Orders: [New orders, delivery logistics, customer requests]
Supply: [Ingredient availability, supplier updates]
```

### Action Items Section
```
⚡ IMMEDIATE ACTIONS
• [Specific task] - Owner: [Name] - Due: [Timeframe]
• [Specific task] - Owner: [Name] - Due: [Timeframe]

📅 UPCOMING DEADLINES
• [Meeting/Deadline] - Date: [Date] - Prep needed: [Yes/No]
• [Regulatory submission] - Date: [Date] - Status: [Current status]
```

## Quality Control Checklist

### Pre-Delivery Verification
- [ ] All high-priority items included
- [ ] Fact-checking completed for all claims
- [ ] Links verified and accessible
- [ ] Content relevance verified for BodyPulse business
- [ ] Regulatory accuracy confirmed
- [ ] Competitive information verified
- [ ] Operations data current and accurate

### Post-Delivery Monitoring
- [ ] Delivery confirmation logged
- [ ] Open rate tracking enabled
- [ ] Click-through monitoring active
- [ ] Feedback collection mechanism active
- [ ] Error reporting system monitored

## Mobile Optimization

### Responsive Design
- Single-column layout for smartphone screens
- Minimum 14pt font size for readability
- Touch-friendly button sizes (minimum 44x44 pixels)
- Optimized image sizes for mobile data speeds

### Quick Actions
- One-tap email replies for follow-up questions
- Direct dial links for urgent contacts
- Calendar integration for meeting scheduling
- Maps integration for location-based alerts

## Analytics & Performance Tracking

### Key Metrics
- **Open Rate**: Target >85% for business-critical communications
- **Click-Through Rate**: Track engagement with external links
- **Mobile Open Rate**: Monitor smartphone vs desktop usage
- **Peak Reading Times**: Optimize delivery timing
- **Content Engagement**: Track which sections get most attention

### Feedback Integration
- Monthly recipient surveys on content usefulness
- Quarterly review of content relevance scoring
- Annual assessment of business impact metrics
- Continuous improvement based on user behavior

## Security & Compliance

### Data Protection
- Encrypted transmission for all sensitive information
- Secure storage of proprietary competitive intelligence
- Access controls for different stakeholder groups
- Audit trails for regulatory compliance tracking

### Regulatory Compliance
- FDA regulations regarding promotional material
- Healthcare privacy requirements (HIPAA considerations)
- Anti-trust compliance for competitive intelligence
- International data transfer regulations (if applicable)