#!/bin/bash

# BodyPulse Morning Brief Automation Script
# Version 1.0 - Health Tech Intelligence System
# Usage: ./bodypulse_brief_generator.sh [date]

set -euo pipefail

# Configuration
DATE=${1:-$(date +%Y-%m-%d)}
WORK_DIR="/tmp/bodypulse_brief_${DATE}"
OUTPUT_DIR="${HOME}/morning_briefs"
LOG_FILE="${WORK_DIR}/brief_generation.log"

# API Keys and Configuration (stored in environment variables)
FDA_API_KEY="${FDA_API_KEY:-}"
NEWS_API_KEY="${NEWS_API_KEY:-}"
WEATHER_API_KEY="${WEATHER_API_KEY:-}"

# Source URLs
FDA_RECALLS_URL="https://www.fda.gov/medical-devices/medical-device-recalls/rss.xml"
FDA_CLEARANCES_URL="https://www.fda.gov/medical-devices/recently-approved-devices/rss.xml"
MASSDEVICE_RSS="https://www.massdevice.com/feed/"
MDDI_RSS="https://www.mddionline.com/rss.xml"

# Create working directories
mkdir -p "${WORK_DIR}" "${OUTPUT_DIR}"
exec 1>"${LOG_FILE}" 2>&1

echo "$(date): Starting BodyPulse Morning Brief Generation for ${DATE}"

# Function to fetch and parse RSS feeds
fetch_rss_feed() {
    local url=$1
    local output_file=$2
    local max_items=${3:-10}
    
    echo "Fetching RSS feed: ${url}"
    curl -s -L "${url}" | \
    xmlstarlet sel -t -m "//item" -v "title" -o "|" -v "link" -o "|" -v "pubDate" -o "|" -v "description" -n | \
    head -n "${max_items}" > "${output_file}" 2>/dev/null || echo "Failed to fetch ${url}" > "${output_file}"
}

# Function to analyze content relevance
analyze_relevance() {
    local content=$1
    local keywords=("BodyPulse" "wearable" "cardiac" "monitor" "remote monitoring" "medical device" "FDA" "510(k)" "PMA" "digital health")
    local score=0
    
    for keyword in "${keywords[@]}"; do
        if echo "${content}" | grep -qi "${keyword}"; then
            score=$((score + 1))
        fi
    done
    
    echo ${score}
}

# Function to fetch FDA data
fetch_fda_data() {
    echo "Fetching FDA data..."
    
    # Fetch recent 510(k) clearances
    curl -s "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfpmn/pmn.cfm" | \
    grep -i "BodyPulse\|wearable\|cardiac\|monitor" | \
    head -5 > "${WORK_DIR}/fda_clearances.txt" || touch "${WORK_DIR}/fda_clearances.txt"
    
    # Fetch recall information
    fetch_rss_feed "${FDA_RECALLS_URL}" "${WORK_DIR}/fda_recalls.txt" 5
}

# Function to fetch industry news
fetch_industry_news() {
    echo "Fetching industry news..."
    
    # Fetch from multiple sources
    fetch_rss_feed "${MASSDEVICE_RSS}" "${WORK_DIR}/massdevice_news.txt" 10
    fetch_rss_feed "${MDDI_RSS}" "${WORK_DIR}/mddi_news.txt" 10
    
    # Filter for relevant content
    cat "${WORK_DIR}/massdevice_news.txt" "${WORK_DIR}/mddi_news.txt" | \
    while IFS='|' read -r title link pubdate description; do
        relevance=$(analyze_relevance "${title} ${description}")
        if [ ${relevance} -ge 2 ]; then
            echo "${relevance}|${title}|${link}|${pubdate}|${description}"
        fi
    done | sort -nr > "${WORK_DIR}/filtered_news.txt"
}

# Function to fetch weather data
fetch_weather_data() {
    echo "Fetching weather data..."
    
    local lat="40.7128"  # Example coordinates (adjust for Cedar Ridge location)
    local lon="-74.0060"
    
    if [ -n "${WEATHER_API_KEY}" ]; then
        curl -s "https://api.openweathermap.org/data/2.5/forecast?lat=${lat}&lon=${lon}&appid=${WEATHER_API_KEY}&units=imperial" | \
        jq -r '.list[0:3] | .[] | "\(.dt_txt): \(.main.temp_max)°F/\(.main.temp_min)°F, \(.weather[0].description)"' > "${WORK_DIR}/weather.txt" 2>/dev/null || touch "${WORK_DIR}/weather.txt"
    else
        echo "Weather API key not configured" > "${WORK_DIR}/weather.txt"
    fi
}

# Function to fetch operations data
fetch_operations_data() {
    echo "Fetching operations data..."
    
    # This would integrate with existing farm management systems
    # For now, create placeholder files that would be populated by other systems
    
    echo "Livestock status: Check farm management system" > "${WORK_DIR}/livestock.txt"
    echo "Crop status: Check greenhouse monitoring system" > "${WORK_DIR}/crops.txt"
    echo "Equipment status: Check maintenance schedule" > "${WORK_DIR}/equipment.txt"
    echo "Sourdough production: Check bakery management system" > "${WORK_DIR}/sourdough.txt"
}

# Function to generate the brief content
generate_brief_content() {
    echo "Generating brief content..."
    
    cat > "${WORK_DIR}/brief_content.md" << 'EOF'
# BodyPulse Morning Brief - ${DATE}

🩺 **BodyPulse Health Tech Intelligence**  
📅 ${DATE} | ⏰ 6:30 AM CST | 📊 Priority Score: AUTO_GENERATED

---

## 🔥 CRITICAL ALERTS
EOF

    # Add FDA alerts if any critical
    if [ -s "${WORK_DIR}/fda_recalls.txt" ]; then
        echo "• **FDA Recall Alert** - Check ${WORK_DIR}/fda_recalls.txt for details" >> "${WORK_DIR}/brief_content.md"
    fi
    
    cat >> "${WORK_DIR}/brief_content.md" << 'EOF'

## 📈 TOP STORIES
EOF

    # Add top filtered news stories
    head -3 "${WORK_DIR}/filtered_news.txt" | while IFS='|' read -r score title link pubdate description; do
        echo "• **${title}** - ${description:0:100}..." >> "${WORK_DIR}/brief_content.md"
    done
    
    cat >> "${WORK_DIR}/brief_content.md" << 'EOF'

---

## 🏥 FDA & REGULATORY
EOF

    # Add FDA content
    if [ -s "${WORK_DIR}/fda_clearances.txt" ]; then
        echo "• Recent 510(k) clearances:" >> "${WORK_DIR}/brief_content.md"
        cat "${WORK_DIR}/fda_clearances.txt" | head -3 | while read line; do
            echo "  - ${line}" >> "${WORK_DIR}/brief_content.md"
        done
    fi
    
    cat >> "${WORK_DIR}/brief_content.md" << 'EOF'

## 💰 MARKET INTELLIGENCE
• Market analysis will be populated by business intelligence systems

## 🔬 COMPETITIVE INTELLIGENCE
• Competitive updates from filtered news sources:
EOF

    # Add competitive intelligence
    grep -i "competitor\|competition\|launch\|product" "${WORK_DIR}/filtered_news.txt" | head -3 | while IFS='|' read -r score title link pubdate description; do
        echo "• ${title}" >> "${WORK_DIR}/brief_content.md"
    done
    
    cat >> "${WORK_DIR}/brief_content.md" << 'EOF'

---

## 🌾 CEDAR RIDGE OPERATIONS
EOF

    # Add weather
    echo "**Weather:**" >> "${WORK_DIR}/brief_content.md"
    cat "${WORK_DIR}/weather.txt" | head -1 >> "${WORK_DIR}/brief_content.md"
    
    # Add operations
    echo "**Livestock:** $(cat ${WORK_DIR}/livestock.txt)" >> "${WORK_DIR}/brief_content.md"
    echo "**Crops:** $(cat ${WORK_DIR}/crops.txt)" >> "${WORK_DIR}/brief_content.md"
    echo "**Equipment:** $(cat ${WORK_DIR}/equipment.txt)" >> "${WORK_DIR}/brief_content.md"
    
    cat >> "${WORK_DIR}/brief_content.md" << 'EOF'

## 🍞 SOURDOUGH BUSINESS
EOF
    echo "**Production:** $(cat ${WORK_DIR}/sourdough.txt)" >> "${WORK_DIR}/brief_content.md"
    
    cat >> "${WORK_DIR}/brief_content.md" << 'EOF'

---

## ⚡ IMMEDIATE ACTIONS
• Review FDA updates for business impact assessment
• Analyze competitive news for strategic implications
• Check weather impact on farm operations

---

*This brief was auto-generated at $(date). For questions or to provide feedback, contact the Business Intelligence team.*
EOF
}

# Function to send the brief
send_brief() {
    echo "Sending brief..."
    
    # This would integrate with email system
    # For now, just create the final file
    cp "${WORK_DIR}/brief_content.md" "${OUTPUT_DIR}/morning_brief_${DATE}.md"
    
    echo "Brief generated: ${OUTPUT_DIR}/morning_brief_${DATE}.md"
}

# Function to cleanup
cleanup() {
    echo "Cleaning up temporary files..."
    # Keep the log file but remove temp working directory
    cp "${LOG_FILE}" "${OUTPUT_DIR}/generation_log_${DATE}.txt" 2>/dev/null || true
    rm -rf "${WORK_DIR}"
}

# Main execution
main() {
    # Install required tools if not present
    if ! command -v xmlstarlet &> /dev/null; then
        echo "Installing xmlstarlet..."
        sudo apt-get update && sudo apt-get install -y xmlstarlet
    fi
    
    if ! command -v jq &> /dev/null; then
        echo "Installing jq..."
        sudo apt-get update && sudo apt-get install -y jq
    fi
    
    # Execute the pipeline
    fetch_fda_data
    fetch_industry_news
    fetch_weather_data
    fetch_operations_data
    generate_brief_content
    send_brief
    cleanup
    
    echo "$(date): BodyPulse Morning Brief generation completed successfully"
}

# Error handling
trap 'echo "Error occurred during brief generation. Check ${LOG_FILE} for details."' ERR

# Run main function
main "$@"