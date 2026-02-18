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