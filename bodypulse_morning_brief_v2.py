#!/usr/bin/env python3
"""
BodyPulse Health Tech Morning Brief Generator
Primary focus: Health/medical technology business management
Secondary: Cedar Ridge Farm & Cedar Ridge Sourdough operations
"""

import json
import sqlite3
import smtplib
import os
import sys
from datetime import datetime, timedelta, date
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
import requests
from typing import Dict, List, Optional
import subprocess

class BodyPulseHealthTechBrief:
    """
    Comprehensive morning brief system for health technology business management
    Primary: BodyPulse health tech operations, market intelligence, regulatory updates
    Secondary: Cedar Ridge Farm & Sourdough operations
    """
    
    def __init__(self, config_path: str = "bodypulse_config.json"):
        self.workspace = Path("/home/epharr/.openclaw/workspace")
        self.config = self._load_config(config_path)
        self.business_data_dir = self.workspace / "business_data"
        self.logs_dir = self.workspace / "logs"
        self.logs_dir.mkdir(exist_ok=True)
        
        # Health tech API configurations
        self.fda_api_key = self.config.get("fda_api_key", "demo_key")
        self.market_data_key = self.config.get("market_data_key", "demo_key")
        self.clinical_trials_key = self.config.get("clinical_trials_key", "demo_key")
        
        # Business configuration
        self.email_config = self.config.get("email", {
            "smtp_server": "smtp.gmail.com",
            "smtp_port": 587,
            "sender": "brief@bodypulse.com",
            "recipients": ["manager@bodypulse.com", "operations@bodypulse.com"],
            "password": ""
        })
        
        # Health tech priorities
        self.medical_device_categories = self.config.get("device_categories", [
            "wearable_health_monitors",
            "diagnostic_equipment", 
            "remote_patient_monitoring",
            "digital_therapeutics",
            "healthcare_software"
        ])
        
        self.brief_data = {}
        
    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from file"""
        config_file = self.workspace / config_path
        if config_file.exists():
            with open(config_file, 'r') as f:
                return json.load(f)
        return self._create_default_config(config_file)
    
    def _create_default_config(self, config_file: Path) -> Dict:
        """Create default configuration file for BodyPulse health tech business"""
        default_config = {
            "company_name": "BodyPulse Health Technologies",
            "business_type": "health_tech_medical_devices",
            "primary_markets": ["consumer_health", "clinical_diagnostics", "remote_monitoring"],
            "fda_api_key": "demo_key",
            "market_data_key": "demo_key",
            "clinical_trials_key": "demo_key",
            "email": {
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "sender": "brief@bodypulse.com",
                "recipients": ["manager@bodypulse.com", "operations@bodypulse.com"],
                "password": ""
            },
            "device_categories": [
                "wearable_health_monitors",
                "diagnostic_equipment", 
                "remote_patient_monitoring",
                "digital_therapeutics",
                "healthcare_software"
            ],
            "alert_thresholds": {
                "fda_update_alert": 1,  # Any FDA update
                "competitor_news_alert": 2,  # Competitor news threshold
                "market_change_alert": 3.0,  # Market change percentage
                "regulatory_deadline_alert": 30,  # Days until deadline
                "clinical_trial_alert": 7  # Days until milestone
            },
            "brief_schedule": {
                "send_time": "06:30",
                "days": ["monday", "tuesday", "wednesday", "thursday", "friday"],
                "include_weekend": False
            },
            "secondary_businesses": {
                "cedar_ridge_farm": True,
                "cedar_ridge_sourdough": True
            }
        }
        
        with open(config_file, 'w') as f:
            json.dump(default_config, f, indent=2)
        
        return default_config
    
    def generate_comprehensive_brief(self) -> Dict:
        """Generate comprehensive health tech business morning brief"""
        self.brief_data = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "company_name": self.config["company_name"],
            "brief_date": date.today().strftime("%B %d, %Y"),
            "day_of_week": date.today().strftime("%A"),
            "business_quarter": self._get_business_quarter(),
            "sections": {}
        }
        
        print("🏥 Generating BodyPulse health tech morning brief...")
        
        # Primary health tech sections
        self._get_regulatory_updates()
        self._get_market_intelligence()
        self._get_competitive_intelligence()
        self._get_clinical_trials_status()
        self._get_product_development_alerts()
        self._get_customer_insights()
        self._get_funding_investment_news()
        self._get_technology_trends()
        self._get_compliance_updates()
        self._get_business_operations_status()
        
        # Secondary business sections
        if self.config["secondary_businesses"]["cedar_ridge_farm"]:
            self._get_farm_status()
        
        if self.config["secondary_businesses"]["cedar_ridge_sourdough"]:
            self._get_sourdough_status()
        
        # Summary sections
        self._get_csa_status()
        self._get_financial_summary()
        self._get_regulatory_compliance()
        self._get_daily_recommendations()
        
        return self.brief_data
    
    def _get_business_quarter(self) -> str:
        """Determine current business quarter"""
        month = date.today().month
        if month in [1, 2, 3]:
            return "Q1"
        elif month in [4, 5, 6]:
            return "Q2"
        elif month in [7, 8, 9]:
            return "Q3"
        else:
            return "Q4"
    
    def _get_regulatory_updates(self):
        """Get FDA and regulatory updates for medical devices"""
        print("🏛️  Checking regulatory updates...")
        
        try:
            # Fetch FDA updates (placeholder implementation)
            fda_updates = self._fetch_fda_updates()
            
            self.brief_data["sections"]["regulatory_updates"] = {
                "fda_device_alerts": fda_updates.get("device_alerts", []),
                "guidance_documents": fda_updates.get("new_guidance", []),
                "recall_notices": fda_updates.get("recalls", []),
                "approval_updates": fda_updates.get("approvals", []),
                "compliance_deadlines": self._get_compliance_deadlines(),
                "regulatory_summary": self._summarize_regulatory_impact(fda_updates)
            }
            
        except Exception as e:
            self.brief_data["sections"]["regulatory_updates"] = {
                "error": f"Regulatory data unavailable: {str(e)}",
                "regulatory_summary": "Unable to fetch regulatory updates - check manually"
            }
    
    def _fetch_fda_updates(self) -> Dict:
        """Fetch FDA updates (placeholder - would integrate with FDA API)"""
        return {
            "device_alerts": [
                {
                    "date": date.today().strftime("%Y-%m-%d"),
                    "type": "Safety Communication",
                    "device_type": "Wearable Health Monitors",
                    "summary": "New guidance on battery safety requirements",
                    "impact": "medium",
                    "action_required": "Review current battery specifications"
                }
            ],
            "new_guidance": [
                {
                    "title": "Digital Health Technologies Guidance",
                    "published_date": (date.today() - timedelta(days=5)).strftime("%Y-%m-%d"),
                    "relevance": "High - affects wearable monitoring devices",
                    "deadline_for_compliance": (date.today() + timedelta(days=90)).strftime("%Y-%m-%d")
                }
            ],
            "recalls": [
                {
                    "company": "Competitor Health Tech Inc",
                    "product": "Heart Rate Monitor Series X",
                    "reason": "Inaccurate readings above 150 BPM",
                    "class": "Class II",
                    "date": (date.today() - timedelta(days=2)).strftime("%Y-%m-%d")
                }
            ],
            "approvals": [
                {
                    "company": "MedTech Solutions",
                    "product": "AI-Powered Diagnostic Patch",
                    "category": "Wearable Diagnostic",
                    "approval_date": (date.today() - timedelta(days=7)).strftime("%Y-%m-%d")
                }
            ]
        }
    
    def _get_compliance_deadlines(self) -> List[Dict]:
        """Get upcoming compliance deadlines"""
        today = date.today()
        deadlines = [
            {
                "requirement": "Q4 FDA User Fee Payment",
                "deadline": (today.replace(month=12, day=31)).strftime("%Y-%m-%d"),
                "days_remaining": (today.replace(month=12, day=31) - today).days,
                "priority": "high",
                "status": "pending"
            },
            {
                "requirement": "Annual Quality System Review",
                "deadline": (today + timedelta(days=45)).strftime("%Y-%m-%d"),
                "days_remaining": 45,
                "priority": "medium",
                "status": "in_progress"
            }
        ]
        return deadlines
    
    def _summarize_regulatory_impact(self, fda_updates: Dict) -> str:
        """Summarize regulatory impact on business"""
        alerts = len(fda_updates.get("device_alerts", []))
        guidance = len(fda_updates.get("new_guidance", []))
        recalls = len(fda_updates.get("recalls", []))
        
        if alerts > 0 or guidance > 0:
            return f"Moderate regulatory activity: {alerts} alerts, {guidance} new guidance documents"
        else:
            return "Low regulatory activity today"
    
    def _get_market_intelligence(self):
        """Get health tech market trends and insights"""
        print("📊 Gathering market intelligence...")
        
        try:
            market_data = self._fetch_market_data()
            
            self.brief_data["sections"]["market_intelligence"] = {
                "market_trends": market_data.get("trends", []),
                "growth_forecasts": market_data.get("forecasts", {}),
                "consumer_adoption": market_data.get("adoption_rates", {}),
                "investment_activity": market_data.get("investment", {}),
                "market_alerts": self._analyze_market_changes(market_data),
                "competitive_landscape": market_data.get("competitor_activity", [])
            }
            
        except Exception as e:
            self.brief_data["sections"]["market_intelligence"] = {
                "error": f"Market data unavailable: {str(e)}",
                "market_alerts": []
            }
    
    def _fetch_market_data(self) -> Dict:
        """Fetch health tech market data (placeholder)"""
        return {
            "trends": [
                {
                    "category": "Wearable Health Monitors",
                    "trend": "Growing demand for continuous glucose monitoring",
                    "growth_rate": 15.2,
                    "time_period": "Q4 2025"
                },
                {
                    "category": "Remote Patient Monitoring",
                    "trend": "Insurance coverage expansion driving adoption",
                    "growth_rate": 22.8,
                    "time_period": "Q4 2025"
                }
            ],
            "forecasts": {
                "wearable_health_market": {
                    "2025_size": "$45.2B",
                    "2026_projection": "$52.8B",
                    "cagr": "16.8%"
                },
                "remote_monitoring_market": {
                    "2025_size": "$18.7B",
                    "2026_projection": "$23.1B",
                    "cagr": "23.5%"
                }
            },
            "adoption_rates": {
                "consumer_wearables": "42% of adults 25-54",
                "clinical_remote_monitoring": "68% of healthcare systems",
                "ai_diagnostic_tools": "31% of medical practices"
            },
            "investment": {
                "total_funding_q4": "$2.8B",
                "deal_count": 47,
                "average_deal_size": "$59.6M",
                "top_investor": "HealthTech Ventures"
            },
            "competitor_activity": [
                {
                    "company": "HealthTech Solutions",
                    "activity": "Launched new cardiac monitoring patch",
                    "market_impact": "High - direct competitor",
                    "date": (date.today() - timedelta(days=3)).strftime("%Y-%m-%d")
                }
            ]
        }
    
    def _analyze_market_changes(self, market_data: Dict) -> List[str]:
        """Analyze significant market changes"""
        alerts = []
        
        for trend in market_data.get("trends", []):
            growth_rate = trend.get("growth_rate", 0)
            if growth_rate > 20:
                alerts.append(f"🚀 High growth opportunity: {trend['category']} growing at {growth_rate}%")
            elif growth_rate < 5:
                alerts.append(f"⚠️ Slowing growth: {trend['category']} at {growth_rate}%")
        
        return alerts
    
    def _get_competitive_intelligence(self):
        """Get competitive intelligence and competitor updates"""
        print("🎯 Gathering competitive intelligence...")
        
        try:
            competitor_data = self._fetch_competitor_updates()
            
            self.brief_data["sections"]["competitive_intelligence"] = {
                "competitor_launches": competitor_data.get("new_products", []),
                "funding_announcements": competitor_data.get("funding", []),
                "partnership_deals": competitor_data.get("partnerships", []),
                "patent_activity": competitor_data.get("patents", []),
                "market_positioning": competitor_data.get("positioning", []),
                "competitive_threats": self._assess_competitive_threats(competitor_data)
            }
            
        except Exception as e:
            self.brief_data["sections"]["competitive_intelligence"] = {
                "error": f"Competitive intelligence unavailable: {str(e)}",
                "competitive_threats": []
            }
    
    def _fetch_competitor_updates(self) -> Dict:
        """Fetch competitor updates (placeholder)"""
        return {
            "new_products": [
                {
                    "company": "CardioTech Inc",
                    "product": "Smart Heart Patch Pro",
                    "launch_date": (date.today() - timedelta(days=14)).strftime("%Y-%m-%d"),
                    "features": "AI-powered arrhythmia detection",
                    "market_segment": "Cardiac Monitoring",
                    "threat_level": "high"
                }
            ],
            "funding": [
                {
                    "company": "MedDevice Corp",
                    "amount": "$45M Series B",
                    "investor": "Healthcare Ventures",
                    "date": (date.today() - timedelta(days=7)).strftime("%Y-%m-%d"),
                    "purpose": "Scale manufacturing and FDA submissions"
                }
            ],
            "partnerships": [
                {
                    "company": "HealthMonitor Systems",
                    "partner": "Mayo Clinic",
                    "type": "Clinical Research Partnership",
                    "date": (date.today() - timedelta(days=5)).strftime("%Y-%m-%d"),
                    "significance": "High - validates technology"
                }
            ],
            "patents": [
                {
                    "company": "BioSensor Technologies",
                    "patent_title": "Non-invasive glucose monitoring system",
                    "filing_date": (date.today() - timedelta(days=21)).strftime("%Y-%m-%d"),
                    "relevance": "Could affect our roadmap"
                }
            ],
            "positioning": [
                {
                    "company": "WearableHealth Inc",
                    "strategy": "Direct-to-consumer focus",
                    "pricing": "Premium positioning at $299",
                    "target_market": "Fitness enthusiasts and health-conscious consumers"
                }
            ]
        }
    
    def _assess_competitive_threats(self, competitor_data: Dict) -> List[str]:
        """Assess competitive threats to BodyPulse"""
        threats = []
        
        for product in competitor_data.get("new_products", []):
            if product.get("threat_level") == "high":
                threats.append(f"🚨 HIGH THREAT: {product['company']} launched {product['product']} in our market segment")
        
        for funding in competitor_data.get("funding", []):
            amount = funding.get("amount", "")
            if "$" in amount and int(amount.split("$")[1].split("M")[0]) > 30:
                threats.append(f"💰 Major funding: {funding['company']} raised {funding['amount']} - increased competitive pressure")
        
        return threats
    
    def _get_clinical_trials_status(self):
        """Get clinical trials status and updates"""
        print("🔬 Checking clinical trials status...")
        
        try:
            trials_data = self._fetch_clinical_trials_data()
            
            self.brief_data["sections"]["clinical_trials"] = {
                "active_trials": trials_data.get("active", []),
                "recruitment_status": trials_data.get("recruitment", []),
                "milestone_updates": trials_data.get("milestones", []),
                "regulatory_submissions": trials_data.get("submissions", []),
                "trial_alerts": self._analyze_trial_progress(trials_data)
            }
            
        except Exception as e:
            self.brief_data["sections"]["clinical_trials"] = {
                "error": f"Clinical trials data unavailable: {str(e)}",
                "trial_alerts": []
            }
    
    def _fetch_clinical_trials_data(self) -> Dict:
        """Fetch clinical trials data (placeholder)"""
        return {
            "active": [
                {
                    "trial_id": "BP-2025-001",
                    "title": "BodyPulse Cardiac Monitoring Accuracy Study",
                    "phase": "Phase III",
                    "enrollment": "247/300 participants",
                    "completion_estimate": "2025-04-15",
                    "status": "on_track"
                }
            ],
            "recruitment": [
                {
                    "trial_id": "BP-2025-002",
                    "title": "Remote Patient Monitoring Efficacy",
                    "needed_participants": 150,
                    "current_enrollment": 89,
                    "days_remaining": 45,
                    "urgency": "high"
                }
            ],
            "milestones": [
                {
                    "trial_id": "BP-2025-001",
                    "milestone": "Primary endpoint analysis",
                    "due_date": (date.today() + timedelta(days=14)).strftime("%Y-%m-%d"),
                    "status": "scheduled",
                    "importance": "critical"
                }
            ],
            "submissions": [
                {
                    "type": "IDE Supplement",
                    "submission_date": (date.today() - timedelta(days=3)).strftime("%Y-%m-%d"),
                    "status": "Under FDA Review",
                    "expected_response": (date.today() + timedelta(days=30)).strftime("%Y-%m-%d")
                }
            ]
        }
    
    def _analyze_trial_progress(self, trials_data: Dict) -> List[str]:
        """Analyze clinical trial progress and alerts"""
        alerts = []
        
        for recruitment in trials_data.get("recruitment", []):
            urgency = recruitment.get("urgency", "medium")
            days_remaining = recruitment.get("days_remaining", 0)
            
            if urgency == "high" and days_remaining < 30:
                alerts.append(f"⚠️ URGENT: Trial {recruitment['trial_id']} needs {recruitment['needed_participants'] - recruitment['current_enrollment']} more participants in {days_remaining} days")
        
        for milestone in trials_data.get("milestones", []):
            due_date = datetime.strptime(milestone["due_date"], "%Y-%m-%d").date()
            days_until = (due_date - date.today()).days
            
            if days_until < 7 and milestone.get("importance") == "critical":
                alerts.append(f"🚨 CRITICAL MILESTONE: {milestone['milestone']} for {milestone['trial_id']} in {days_until} days")
        
        return alerts
    
    def _get_product_development_alerts(self):
        """Get product development pipeline updates"""
        print("⚙️  Checking product development status...")
        
        try:
            dev_data = self._fetch_product_development_data()
            
            self.brief_data["sections"]["product_development"] = {
                "pipeline_status": dev_data.get("pipeline", []),
                "milestone_alerts": dev_data.get("milestones", []),
                "resource_allocation": dev_data.get("resources", {}),
                "technical_challenges": dev_data.get("challenges", []),
                "development_priorities": dev_data.get("priorities", []),
                "launch_readiness": dev_data.get("launch_prep", {})
            }
            
        except Exception as e:
            self.brief_data["sections"]["product_development"] = {
                "error": f"Product development data unavailable: {str(e)}",
                "milestone_alerts": []
            }
    
    def _fetch_product_development_data(self) -> Dict:
        """Fetch product development data (placeholder)"""
        return {
            "pipeline": [
                {
                    "product": "BodyPulse Cardio Pro 2.0",
                    "stage": "Final Testing",
                    "completion_percentage": 87,
                    "expected_launch": "2025-06-15",
                    "critical_path": "FDA 510k submission",
                    "risk_level": "medium"
                },
                {
                    "product": "Sleep Monitor Patch",
                    "stage": "Prototype Development",
                    "completion_percentage": 45,
                    "expected_launch": "2025-11-30",
                    "critical_path": "Sensor accuracy validation",
                    "risk_level": "high"
                }
            ],
            "milestones": [
                {
                    "project": "Cardio Pro 2.0",
                    "milestone": "Clinical validation complete",
                    "due_date": (date.today() + timedelta(days=21)).strftime("%Y-%m-%d"),
                    "status": "on_track",
                    "priority": "high"
                }
            ],
            "resources": {
                "engineering_capacity": "78% allocated",
                "testing_lab_availability": "Limited - 2 week backlog",
                "regulatory_consultant": "Available - 40 hours/month remaining"
            },
            "challenges": [
                {
                    "issue": "Sensor accuracy below target in cold conditions",
                    "impact": "High - affects product reliability",
                    "resolution_target": (date.today() + timedelta(days=14)).strftime("%Y-%m-%d"),
                    "owner": "Engineering Team Alpha"
                }
            ],
            "priorities": [
                "Complete Cardio Pro 2.0 clinical validation",
                "Resolve sensor accuracy issues in Sleep Monitor",
                "Prepare FDA submission documentation"
            ],
            "launch_prep": {
                "marketing_ready": "65%",
                "manufacturing_ready": "40%",
                "sales_training": "20%",
                "customer_support_ready": "10%"
            }
        }
    
    def _get_customer_insights(self):
        """Get customer feedback and market insights"""
        print("👥 Gathering customer insights...")
        
        try:
            customer_data = self._fetch_customer_data()
            
            self.brief_data["sections"]["customer_insights"] = {
                "satisfaction_scores": customer_data.get("satisfaction", {}),
                "feature_requests": customer_data.get("feature_requests", []),
                "usage_analytics": customer_data.get("usage_data", {}),
                "support_tickets": customer_data.get("support_issues", []),
                "churn_analysis": customer_data.get("churn_data", {}),
                "customer_alerts": self._analyze_customer_issues(customer_data)
            }
            
        except Exception as e:
            self.brief_data["sections"]["customer_insights"] = {
                "error": f"Customer data unavailable: {str(e)}",
                "customer_alerts": []
            }
    
    def _fetch_customer_data(self) -> Dict:
        """Fetch customer data (placeholder)"""
        return {
            "satisfaction": {
                "overall_score": 4.2,
                "last_month_score": 4.1,
                "trend": "improving",
                "key_strengths": ["Device accuracy", "Battery life", "App usability"],
                "improvement_areas": ["Sync speed", "Customer support response time"]
            },
            "feature_requests": [
                {
                    "feature": "Blood oxygen monitoring",
                    "request_count": 247,
                    "priority_score": 8.7,
                    "implementation_complexity": "medium"
                },
                {
                    "feature": "Sleep apnea detection",
                    "request_count": 189,
                    "priority_score": 9.2,
                    "implementation_complexity": "high"
                }
            ],
            "usage_data": {
                "daily_active_users": 12450,
                "average_session_duration": "6.2 minutes",
                "feature_usage": {
                    "heart_rate_monitoring": "89%",
                    "activity_tracking": "76%",
                    "sleep_analysis": "63%"
                }
            },
            "support_issues": [
                {
                    "issue": "Device not syncing with app",
                    "frequency": "increasing",
                    "last_24h": 23,
                    "severity": "medium",
                    "resolution_target": (date.today() + timedelta(days=3)).strftime("%Y-%m-%d")
                }
            ],
            "churn_data": {
                "monthly_churn_rate": "2.3%",
                "primary_reasons": ["Device malfunction", "Poor customer support", "Competitor switching"],
                "retention_improvement": "0.5% vs last month"
            }
        }
    
    def _analyze_customer_issues(self, customer_data: Dict) -> List[str]:
        """Analyze customer issues and generate alerts"""
        alerts = []
        
        support_issues = customer_data.get("support_issues", [])
        for issue in support_issues:
            if issue.get("frequency") == "increasing" and issue.get("last_24h", 0) > 20:
                alerts.append(f"⚠️ Support issue trending: {issue['issue']} ({issue['last_24h']} cases in 24h)")
        
        churn_data = customer_data.get("churn_data", {})
        churn_rate = float(churn_data.get("monthly_churn_rate", "0%").replace("%", ""))
        if churn_rate > 3.0:
            alerts.append(f"🚨 High churn rate: {churn_rate}% monthly - investigate retention strategies")
        
        return alerts
    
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