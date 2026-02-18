    def _get_funding_investment_news(self):
        """Get funding and investment news relevant to health tech"""
        print("💰 Gathering funding and investment news...")
        
        try:
            funding_data = self._fetch_funding_data()
            
            self.brief_data["sections"]["funding_investment"] = {
                "recent_funding": funding_data.get("recent_deals", []),
                "valuation_trends": funding_data.get("valuations", {}),
                "investor_activity": funding_data.get("investor_moves", []),
                "ipo_activity": funding_data.get("ipo_news", []),
                "funding_alerts": self._analyze_funding_trends(funding_data)
            }
            
        except Exception as e:
            self.brief_data["sections"]["funding_investment"] = {
                "error": f"Funding data unavailable: {str(e)}",
                "funding_alerts": []
            }
    
    def _fetch_funding_data(self) -> Dict:
        """Fetch funding data (placeholder)"""
        return {
            "recent_deals": [
                {
                    "company": "HealthTech Innovations",
                    "amount": "$75M Series C",
                    "valuation": "$425M",
                    "lead_investor": "Andreessen Horowitz",
                    "date": (date.today() - timedelta(days=2)).strftime("%Y-%m-%d"),
                    "focus": "AI-powered diagnostic tools"
                },
                {
                    "company": "MedDevice Startup",
                    "amount": "$25M Series A",
                    "valuation": "$100M",
                    "lead_investor": "Google Ventures",
                    "date": (date.today() - timedelta(days=5)).strftime("%Y-%m-%d"),
                    "focus": "Wearable cardiac monitors"
                }
            ],
            "valuations": {
                "average_series_a": "$45M",
                "average_series_b": "$125M",
                "valuation_multiples": "8.5x revenue",
                "trend": "increasing"
            },
            "investor_moves": [
                {
                    "investor": "Sequoia Capital",
                    "action": "New $500M health tech fund",
                    "focus_areas": ["Digital therapeutics", "Remote monitoring", "AI diagnostics"],
                    "announcement_date": (date.today() - timedelta(days=7)).strftime("%Y-%m-%d")
                }
            ],
            "ipo_news": [
                {
                    "company": "HealthCorp Inc",
                    "status": "Filed S-1",
                    "expected_valuation": "$2.1B",
                    "expected_date": "Q2 2026",
                    "focus": "Medical device software"
                }
            ]
        }
    
    def _analyze_funding_trends(self, funding_data: Dict) -> List[str]:
        """Analyze funding trends and generate alerts"""
        alerts = []
        
        valuations = funding_data.get("valuations", {})
        if valuations.get("trend") == "increasing":
            alerts.append("📈 Positive funding environment: Valuation multiples increasing")
        
        recent_deals = funding_data.get("recent_deals", [])
        for deal in recent_deals:
            amount = deal.get("amount", "")
            if "$" in amount and "M" in amount:
                amount_num = int(amount.split("$")[1].split("M")[0])
                if amount_num > 50:
                    alerts.append(f"💰 Major funding: {deal['company']} raised {deal['amount']} in our space")
        
        return alerts
    
    def _get_farm_status(self):
        """Get Cedar Ridge Farm status (secondary priority)"""
        print("🌾 Checking Cedar Ridge Farm status...")
        
        try:
            # Load existing farm data
            farm_file = self.workspace / "farm_data" / "farm_summary.json"
            if farm_file.exists():
                with open(farm_file, 'r') as f:
                    farm_data = json.load(f)
            else:
                farm_data = self._generate_farm_placeholder()
            
            self.brief_data["sections"]["cedar_ridge_farm"] = {
                "priority_level": "secondary",
                "daily_summary": farm_data.get("daily_summary", {}),
                "weather_impact": farm_data.get("weather_impact", []),
                "operational_priorities": farm_data.get("priorities", []),
                "financial_snapshot": farm_data.get("financial", {}),
                "farm_alerts": self._analyze_farm_alerts(farm_data)
            }
            
        except Exception as e:
            self.brief_data["sections"]["cedar_ridge_farm"] = {
                "error": f"Farm data unavailable: {str(e)}",
                "priority_level": "secondary",
                "farm_alerts": []
            }
    
    def _generate_farm_placeholder(self) -> Dict:
        """Generate placeholder farm data"""
        return {
            "daily_summary": {
                "total_animals": 45,
                "active_plantings": 12,
                "equipment_status": "Operational",
                "csa_members": 68
            },
            "weather_impact": ["Good planting conditions today", "Irrigation recommended for tomatoes"],
            "priorities": ["Monitor cattle health", "Harvest ready crops", "Equipment maintenance"],
            "financial": {
                "weekly_revenue": "$3,200",
                "expenses": "$1,850",
                "profit_margin": "42%"
            }
        }
    
    def _analyze_farm_alerts(self, farm_data: Dict) -> List[str]:
        """Analyze farm alerts"""
        alerts = []
        
        summary = farm_data.get("daily_summary", {})
        if summary.get("equipment_status") != "Operational":
            alerts.append("🚜 Farm equipment issue: " + summary.get("equipment_status", "Unknown"))
        
        return alerts
    
    def _get_sourdough_status(self):
        """Get Cedar Ridge Sourdough status (secondary priority)"""
        print("🍞 Checking Cedar Ridge Sourdough status...")
        
        try:
            # Generate sourdough business data
            sourdough_data = self._generate_sourdough_data()
            
            self.brief_data["sections"]["cedar_ridge_sourdough"] = {
                "priority_level": "secondary",
                "production_status": sourdough_data.get("production", {}),
                "sales_summary": sourdough_data.get("sales", {}),
                "inventory_status": sourdough_data.get("inventory", {}),
                "customer_feedback": sourdough_data.get("feedback", []),
                "sourdough_alerts": self._analyze_sourdough_alerts(sourdough_data)
            }
            
        except Exception as e:
            self.brief_data["sections"]["cedar_ridge_sourdough"] = {
                "error": f"Sourdough data unavailable: {str(e)}",
                "priority_level": "secondary",
                "sourdough_alerts": []
            }
    
    def _generate_sourdough_data(self) -> Dict:
        """Generate sourdough business data"""
        return {
            "production": {
                "loaves_baked_today": 24,
                "starter_health": "Active and vigorous",
                "production_capacity": "85%",
                "quality_rating": "4.8/5.0"
            },
            "sales": {
                "daily_revenue": "$480",
                "weekly_trend": "+12%",
                "top_selling_products": ["Classic Sourdough", "Seeded Multigrain", "Cinnamon Raisin"],
                "customer_count": 32
            },
            "inventory": {
                "flour_stock": "2 weeks",
                "packaging_supplies": "Adequate",
                "starter_maintenance": "On schedule"
            },
            "feedback": [
                "Excellent crust texture",
                "Perfect sour flavor",
                "Great for sandwiches"
            ]
        }
    
    def _analyze_sourdough_alerts(self, sourdough_data: Dict) -> List[str]:
        """Analyze sourdough business alerts"""
        alerts = []
        
        production = sourdough_data.get("production", {})
        if production.get("starter_health") != "Active and vigorous":
            alerts.append("🥖 Starter health issue: " + production.get("starter_health", "Unknown"))
        
        inventory = sourdough_data.get("inventory", {})
        if inventory.get("flour_stock") == "Low":
            alerts.append("🌾 Low flour inventory - reorder needed")
        
        return alerts
    
    def _get_csa_status(self):
        """Get Community Supported Agriculture (CSA) status - placeholder"""
        print("📦 Checking CSA status...")
        
        self.brief_data["sections"]["csa_status"] = {
            "summary": "CSA operations integrated into farm status",
            "priority_level": "secondary"
        }
    
    def _get_financial_summary(self):
        """Get financial summary for all businesses"""
        print("💰 Generating financial summary...")
        
        bodypulse_financial = self.brief_data["sections"].get("business_operations", {}).get("financial_summary", {})
        farm_financial = self.brief_data["sections"].get("cedar_ridge_farm", {}).get("financial_snapshot", {})
        sourdough_financial = self.brief_data["sections"].get("cedar_ridge_sourdough", {}).get("sales_summary", {})
        
        self.brief_data["sections"]["financial_summary"] = {
            "bodypulse_health_tech": bodypulse_financial,
            "cedar_ridge_farm": farm_financial,
            "cedar_ridge_sourdough": sourdough_financial,
            "combined_revenue": "Combined business revenue summary",
            "priority_level": "primary"
        }
    
    def _get_regulatory_compliance(self):
        """Get regulatory compliance summary"""
        print("📋 Generating regulatory compliance summary...")
        
        regulatory_updates = self.brief_data["sections"].get("regulatory_updates", {})
        compliance_updates = self.brief_data["sections"].get("compliance_updates", {})
        
        self.brief_data["sections"]["regulatory_compliance_summary"] = {
            "regulatory_updates": regulatory_updates,
            "compliance_status": compliance_updates,
            "priority_level": "primary"
        }
    
    def _get_daily_recommendations(self):
        """Generate daily recommendations based on all data"""
        print("🎯 Generating daily recommendations...")
        
        # Collect all alerts across sections
        all_alerts = []
        
        # Health tech alerts
        for section in ["regulatory_updates", "market_intelligence", "competitive_intelligence", 
                       "clinical_trials", "product_development", "customer_insights", "business_operations"]:
            section_data = self.brief_data["sections"].get(section, {})
            if "alerts" in section_data:
                all_alerts.extend(section_data["alerts"])
        
        # Secondary business alerts
        for business in ["cedar_ridge_farm", "cedar_ridge_sourdough"]:
            business_data = self.brief_data["sections"].get(business, {})
            if "alerts" in business_data:
                all_alerts.extend(business_data["alerts"])
        
        # Generate priority recommendations
        urgent_count = len([alert for alert in all_alerts if "🚨" in alert or "URGENT" in alert])
        important_count = len([alert for alert in all_alerts if "⚠️" in alert or "HIGH" in alert])
        
        recommendations = []
        
        if urgent_count > 0:
            recommendations.append(f"🚨 IMMEDIATE ACTION REQUIRED: {urgent_count} urgent items need attention")
        
        if important_count > 0:
            recommendations.append(f"⚠️ PRIORITY ITEMS: {important_count} important items to address today")
        
        # Add specific business recommendations
        recommendations.extend([
            "📊 Review health tech market intelligence for new opportunities",
            "🏛️ Check regulatory deadlines and compliance requirements",
            "👥 Monitor customer feedback trends and support issues",
            "🌾 Review farm weather conditions and operational priorities"
        ])
        
        self.brief_data["sections"]["daily_recommendations"] = {
            "priority_actions": recommendations,
            "total_alerts": len(all_alerts),
            "urgent_count": urgent_count,
            "important_count": important_count
        }
    
    def generate_html_brief(self) -> str:
        """Generate HTML formatted brief for email"""
        brief = self.brief_data
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>BodyPulse Health Tech Morning Brief</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background: #2c5aa0; color: white; padding: 20px; border-radius: 5px; }}
                .section {{ margin: 20px 0; padding: 15px; border-left: 4px solid #2c5aa0; background: #f8f9fa; }}
                .alert {{ background: #fff3cd; border: 1px solid #ffeaa7; padding: 10px; margin: 10px 0; border-radius: 3px; }}
                .urgent {{ background: #f8d7da; border-color: #f5c6cb; }}
                .secondary {{ background: #e9ecef; border-left-color: #6c757d; }}
                .metric {{ display: inline-block; margin: 10px 20px 10px 0; }}
                .metric-value {{ font-size: 24px; font-weight: bold; color: #2c5aa0; }}
                .metric-label {{ font-size: 12px; color: #666; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🏥 BodyPulse Health Tech Morning Brief</h1>
                <p>{brief['brief_date']} | {brief['day_of_week']} | {brief['business_quarter']}</p>
            </div>
            
            <div class="section">
                <h2>🎯 Daily Recommendations</h2>
                <div class="metric">
                    <div class="metric-value">{brief['sections']['daily_recommendations']['total_alerts']}</div>
                    <div class="metric-label">Total Alerts</div>
                </div>
                <div class="metric">
                    <div class="metric-value">{brief['sections']['daily_recommendations']['urgent_count']}</div>
                    <div class="metric-label">Urgent</div>
                </div>
                <div class="metric">
                    <div class="metric-value">{brief['sections']['daily_recommendations']['important_count']}</div>
                    <div class="metric-label">Important</div>
                </div>
                
                {''.join([f'<div class="alert urgent">{rec}</div>' if '🚨' in rec else f'<div class="alert">{rec}</div>' for rec in brief['sections']['daily_recommendations']['priority_actions']])}
            </div>
            
            <div class="section">
                <h2>🏛️ Regulatory Updates</h2>
                <p><strong>Summary:</strong> {brief['sections']['regulatory_updates']['regulatory_summary']}</p>
                <p><strong>FDA Device Alerts:</strong> {len(brief['sections']['regulatory_updates']['fda_device_alerts'])}</p>
                <p><strong>New Guidance:</strong> {len(brief['sections']['regulatory_updates']['guidance_documents'])}</p>
            </div>
            
            <div class="section">
                <h2>📊 Market Intelligence</h2>
                <p><strong>Wearable Health Market:</strong> {brief['sections']['market_intelligence']['growth_forecasts']['wearable_health_market']['2025_size']} → {brief['sections']['market_intelligence']['growth_forecasts']['wearable_health_market']['2026_projection']} ({brief['sections']['market_intelligence']['growth_forecasts']['wearable_health_market']['cagr']} CAGR)</p>
                <p><strong>Investment Activity:</strong> {brief['sections']['market_intelligence']['investment_activity']['total_funding_q4']} total funding this quarter</p>
            </div>
            
            <div class="section">
                <h2>🎯 Competitive Intelligence</h2>
                <p><strong>New Product Launches:</strong> {len(brief['sections']['competitive_intelligence']['competitor_launches'])}</p>
                <p><strong>Funding Announcements:</strong> {len(brief['sections']['competitive_intelligence']['funding_announcements'])}</p>
                {''.join([f'<div class="alert urgent">{threat}</div>' for threat in brief['sections']['competitive_intelligence']['competitive_threats']])}
            </div>
            
            <div class="section secondary">
                <h2>🌾 Cedar Ridge Farm (Secondary)</h2>
                <p><strong>Status:</strong> {brief['sections']['cedar_ridge_farm']['daily_summary']['equipment_status']}</p>
                <p><strong>Animals:</strong> {brief['sections']['cedar_ridge_farm']['daily_summary']['total_animals']} | <strong>Plantings:</strong> {brief['sections']['cedar_ridge_farm']['daily_summary']['active_plantings']}</p>
                <p><strong>Weekly Revenue:</strong> {brief['sections']['cedar_ridge_farm']['financial_snapshot']['weekly_revenue']}</p>
            </div>
            
            <div class="section secondary">
                <h2>🍞 Cedar Ridge Sourdough (Secondary)</h2>
                <p><strong>Production:</strong> {brief['sections']['cedar_ridge_sourdough']['production_status']['loaves_baked_today']} loaves today</p>
                <p><strong>Daily Revenue:</strong> {brief['sections']['cedar_ridge_sourdough']['sales_summary']['daily_revenue']}</p>
                <p><strong>Starter Health:</strong> {brief['sections']['cedar_ridge_sourdough']['production_status']['starter_health']}</p>
            </div>
            
            <div style="margin-top: 30px; padding: 15px; background: #e9ecef; border-radius: 5px; text-align: center;">
                <p><em>Generated at {brief['timestamp']} by BodyPulse Health Tech Brief System</em></p>
                <p><strong>Next brief:</strong> Tomorrow at 6:30 AM</p>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def send_email_brief(self, html_content: str):
        """Send the brief via email"""
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"BodyPulse Morning Brief - {self.brief_data['brief_date']}"
            msg['From'] = self.email_config['sender']
            msg['To'] = ', '.join(self.email_config['recipients'])
            
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Placeholder for actual email sending
            print(f"📧 Email brief prepared for: {', '.join(self.email_config['recipients'])}")
            print("Note: Configure email credentials to enable actual sending")
            
        except Exception as e:
            print(f"Error sending email: {str(e)}")
    
    def save_brief_to_file(self, html_content: str):
        """Save brief to file for review"""
        try:
            filename = f"bodypulse_brief_{date.today().strftime('%Y%m%d')}.html"
            filepath = self.logs_dir / filename
            
            with open(filepath, 'w') as f:
                f.write(html_content)
            
            print(f"💾 Brief saved to: {filepath}")
            return filepath
            
        except Exception as e:
            print(f"Error saving brief: {str(e)}")
            return None
    
    def run_full_brief_generation(self):
        """Run the complete brief generation and distribution process"""
        print("🚀 Starting BodyPulse Health Tech Morning Brief Generation")
        print("=" * 60)
        
        # Generate comprehensive data
        brief_data = self.generate_comprehensive_brief()
        
        # Generate HTML
        html_content = self.generate_html_brief()
        
        # Save to file
        saved_file = self.save_brief_to_file(html_content)
        
        # Send email (placeholder)
        self.send_email_brief(html_content)
        
        print("\n" + "=" * 60)
        print(f"✅ Brief generation complete!")
        print(f"📊 Generated {len(brief_data['sections'])} sections")
        print(f"🚨 {brief_data['sections']['daily_recommendations']['urgent_count']} urgent items")
        print(f"⚠️ {brief_data['sections']['daily_recommendations']['important_count']} important items")
        
        if saved_file:
            print(f"💾 Saved to: {saved_file}")
        
        return brief_data

if __name__ == "__main__":
    # Initialize and run the brief system
    brief_system = BodyPulseHealthTechBrief()
    brief_data = brief_system.run_full_brief_generation()
    
    # Print summary to console
    print(f"\n📋 BRIEF SUMMARY:")
    print(f"Primary: BodyPulse Health Tech operations")
    print(f"Secondary: Cedar Ridge Farm & Sourdough")
    print(f"Generated: {brief_data['timestamp']}")
    print(f"Sections: {len(brief_data['sections'])}")