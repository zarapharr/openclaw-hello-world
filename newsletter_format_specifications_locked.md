# THE DAILY CIRCUIT - LOCKED STANDARD FORMAT SPECIFICATIONS

## Status: PERMANENT STANDARD (Approved February 15, 2026)
**This format is now locked and must be used for all future newsletter deliveries. No deviations allowed without explicit user approval.**

---

## 🎯 FORMAT OVERVIEW

**THE DAILY CIRCUIT** is a mobile-first, professional newsletter delivering grounded intelligence for practical people. This specification documents the exact formatting, design principles, and content structure that received user approval.

---

## 📱 MOBILE-FIRST DESIGN PRINCIPLES

### Core Requirements
- **Single-column layout** that stacks perfectly on mobile devices
- **Minimum 320px width** for mobile compatibility
- **Touch-friendly targets** with minimum 44px tap areas
- **Generous white space** for easy thumb scrolling
- **System font stack** for reliability across all email clients

### Typography Standards
```
Body Text: 16px minimum on mobile, 1.6 line height
Headlines: 24-28px, font-weight 700
Subheadings: 18-20px, font-weight 600
Metadata: 13-14px, font-weight 400
```

### Color Palette (Locked)
```
Primary Blue: #2563eb (Header background)
Dark Text: #1a1a1a (Primary content)
Medium Text: #4b5563 (Secondary content)
Light Text: #9ca3af (Metadata)
Background: #ffffff (Clean white)
Border Gray: #e5e7eb (Section separators)
```

---

## 🏗️ STRUCTURAL SPECIFICATIONS

### 1. HEADER SECTION (Required)
```html
<div class="email-header">
    <h1>THE DAILY CIRCUIT</h1>
    <p class="tagline">Grounded Intelligence for Practical People</p>
    <p class="date">[Day], [Month] [Date], [Year]</p>
</div>
```

**Specifications:**
- Blue gradient background (#2563eb)
- White text with hierarchy
- 32px padding desktop, 24px mobile
- Center-aligned text

### 2. CONTENT CONTAINER (Required)
```html
<div class="email-content">
    <!-- All sections go here -->
</div>
```

**Specifications:**
- Max-width: 600px
- 32px padding desktop, 24px mobile
- Clean white background
- Subtle shadow for depth

---

## 📰 CONTENT SECTIONS (In Order)

### Section 1: 🌤️ OLATHE WEATHER | 66061
**Format Requirements:**
- Weather card with blue gradient background
- Today's forecast with specific conditions
- Tonight's forecast with actionable details
- Holiday/extended forecast when applicable
- Source attribution required (weather.gov)

**Content Standards:**
- Specific temperature ranges (62°F, not "low 60s")
- Wind conditions and direction
- Precipitation probability
- Local relevance (Olathe, KS 66061)

### Section 2: 💓 BODYPULSE: HEALTH TECH THAT MATTERS
**Writing Style (LOCKED):**
- Lead with business implications
- Include specific regulatory updates (FDA, CE marking)
- Focus on reimbursement and insurance coverage
- Use concrete data points and percentages
- Avoid consumer-focused hype

**Required Elements:**
- Reality check opening
- Specific business impact
- Regulatory timeline updates
- Market data with sources

### Section 3: 🤖 AI DEVELOPMENTS THAT MATTER
**Content Requirements:**
- Enterprise adoption data (survey results, percentages)
- Regulatory reality (EU AI Act, compliance timelines)
- ROI data and payback periods
- Industry-specific applications
- "Red Flag" section for vendor promises vs. reality

**Data Standards:**
- Survey data from reputable sources (McKinsey, Deloitte)
- Specific adoption percentages
- Real implementation timelines
- Business case studies with numbers

### Section 4: 📈 MARKET REALITY CHECKS
**Format Requirements:**
- Interest rate environment analysis
- Energy sector fundamentals
- Housing market math with calculations
- Stock market context without speculation
- Specific data points and timelines

**Calculation Standards:**
- Mortgage payment examples with actual numbers
- Percentage changes with context
- Timeline expectations based on data
- Source attribution for all figures

### Section 5: 🎯 TODAY'S TASKS & IMPROVEMENTS
**Structure Requirements:**
- Weekly planning optimization
- Digital declutter recommendations
- Financial maintenance reminders
- Health baseline establishment
- Success metrics and dropout prevention data

**Actionability Standards:**
- Specific time recommendations (Sunday planning)
- Measurable metrics and baselines
- Research-backed success rates
- Practical implementation steps

### Section 6: 📰 GENERAL NEWS ROUNDUP
**Content Requirements:**
- Top Fox News stories with business implications
- AI industry moves and enterprise adoption
- Health & fitness tech developments
- Brief summaries (2-3 sentences max)
- Direct links to original articles
- Focus on implications for your companies

### Section 7: 🔗 VERIFIED NEWS SOURCES
**Required Attribution:**
- National Weather Service (weather.gov)
- Federal Reserve Economic Data (fred.stlouisfed.org)
- Primary source documents
- Reuters, JAMA, Pew Research, McKinsey reports
- Direct article links with URLs

### Section 8: 🔌 CIRCUIT BREAKERS
**Q&A Format (LOCKED):**
- Common business questions
- Data-driven responses with specific percentages
- Business context explaining relevance
- No speculation or opinion-based answers

---

## 🎨 DESIGN ELEMENTS

### Section Headers
```html
<div class="section-header">
    <span class="section-icon">[emoji]</span>
    <h2 class="section-title">[SECTION TITLE]</h2>
</div>
```

**Specifications:**
- Emoji icons as visual anchors
- 2px bottom border for separation
- 20px margin-bottom
- Consistent alignment

### News Items
```html
<div class="news-item [impact-level]">
    <div class="news-title">[Title]</div>
    <div class="news-content">[Content]</div>
    <div class="news-impact">[Impact Statement]</div>
</div>
```

**Impact Levels:**
- `high-impact`: Red border, light red background
- `medium-impact`: Orange border, light orange background  
- Default: Blue border, light gray background

### Action Cards
```html
<div class="action-card">
    <div class="action-priority">[Priority Level]</div>
    <div class="action-text">[Action Text]</div>
</div>
```

**Specifications:**
- Green border and background
- Uppercase priority labels
- Specific, actionable content

---

## 📱 RESPONSIVE DESIGN ELEMENTS

### Mobile Breakpoints
```css
@media screen and (max-width: 600px) {
    /* Mobile-specific styles */
}
```

### Mobile Adjustments
- Reduced padding (24px → 16px)
- Smaller font sizes (maintain readability)
- Single-column layout maintained
- Touch-friendly tap targets
- Optimized image scaling

### Dark Mode Support
```css
@media (prefers-color-scheme: dark) {
    /* Dark mode color adjustments */
}
```

**Dark Mode Requirements:**
- Invert background/text colors appropriately
- Maintain contrast ratios
- Preserve visual hierarchy
- Adjust border colors for visibility

---

## 🔧 TECHNICAL IMPLEMENTATION

### CSS Requirements
- **Inline CSS** for maximum email client compatibility
- **Table-based layout** as fallback for older clients
- **System font stack** for reliability
- **Proper alt text** for all images
- **Mobile meta tags** for proper scaling

### Email Client Compatibility
- Tested on Gmail, Outlook, Apple Mail
- Fallback fonts for all clients
- Alt text for image blocking scenarios
- Proper text/html ratio for spam filters

### Performance Standards
- Maximum 100KB total size
- Optimized images with compression
- Minimal external dependencies
- Fast loading on mobile connections

---

## 📧 DELIVERY SPECIFICATIONS

### Sender Configuration (LOCKED)
- **From Address:** eric-newsletter@agentmail.to
- **Subject Line:** Professional, content-specific
- **Delivery Time:** 6:30 AM CST daily
- **Format:** HTML with text fallback
- **Tracking:** Message ID confirmation required

### Subject Line Standards
- Include date when relevant
- Reference key content topics
- Professional tone, no clickbait
- Maximum 60 characters for mobile display

---

## ✅ QUALITY ASSURANCE CHECKLIST

### Pre-Delivery Requirements
- [ ] All sections present in correct order
- [ ] Mobile responsiveness verified
- [ ] All links functional and attributed
- [ ] Sources properly cited
- [ ] Content follows business-focused tone
- [ ] No speculation or hype language
- [ ] Specific data points included
- [ ] Professional formatting confirmed

### Content Standards
- [ ] Reality-based analysis only
- [ ] All statistics attributed to sources
- [ ] Business implications clearly stated
- [ ] No consumer-focused hype
- [ ] Specific timelines and percentages
- [ ] Actionable insights provided
- [ ] Professional language maintained

### Technical Verification
- [ ] HTML validates properly
- [ ] Mobile display tested
- [ ] Dark mode functional
- [ ] All emojis render correctly
- [ ] Text fallback available
- [ ] Spam score acceptable
- [ ] Delivery confirmation enabled

---

## 🚫 PROHIBITED ELEMENTS

### Content Restrictions
- No consumer product reviews
- No political commentary
- No speculation or predictions
- No clickbait headlines
- No unverified claims
- No promotional content
- No personal opinions

### Technical Restrictions
- No external JavaScript
- No large images (>50KB)
- No custom web fonts
- No complex animations
- No tracking pixels (privacy-focused)

---

## 📊 SUCCESS METRICS

### Delivery Metrics
- 100% delivery confirmation rate
- Zero spam folder placement
- All links functional post-delivery
- Mobile readability confirmed

### Content Metrics
- Business relevance verified
- Source attribution complete
- Data accuracy confirmed
- Professional tone maintained

---

## 🔒 LOCKED STANDARDS

**This format is now permanently locked.** Any changes require explicit user approval. The following elements are frozen:

1. **Content structure and order**
2. **Visual design and color scheme**
3. **Mobile-first responsive approach**
4. **Business-focused writing style**
5. **Source attribution requirements**
6. **Technical implementation standards**
7. **Delivery configuration**

---

## 📅 IMPLEMENTATION DATE

**Locked: February 15, 2026 at 10:54 AM CST**

This specification becomes the permanent standard for all future newsletter deliveries. Any deviation requires explicit written approval from the user.

**Document Version:** 1.0  
**Last Updated:** February 15, 2026  
**Status:** PERMANENT STANDARD (LOCKED)