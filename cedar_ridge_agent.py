# Cedar Ridge Farm Business Manager Sub-Agent
# cedar_ridge_agent.py

import json
import datetime
from typing import Dict, List, Optional, Any
import re
from pathlib import Path

# Import the farm management system
from farm_manager import CedarRidgeFarmManager, quick_farm_check, quick_decision

class CedarRidgeFarmAgent:
    """
    Cedar Ridge Farm Business Manager Sub-Agent
    
    Specialized agricultural operations manager optimized for:
    - Fast decision-making in field conditions
    - Weather-aware operational planning
    - Seasonal agricultural timing
    - Integrated livestock, crop, equipment, and CSA management
    """
    
    def __init__(self):
        self.farm_manager = CedarRidgeFarmManager()
        self.context = {
            "last_weather_check": None,
            "seasonal_alerts": [],
            "priority_tasks": [],
            "recent_decisions": []
        }
        
        # Command patterns for natural language processing
        self.command_patterns = {
            "daily_check": r"(daily|morning|status|dashboard|overview)",
            "livestock": r"(animal|livestock|cow|pig|chicken|sheep|goat|cattle|herd|flock)",
            "crops": r"(crop|plant|harvest|bed|field|garden|tomato|lettuce|vegetable)",
            "equipment": r"(equipment|tractor|mower|tool|maintenance|repair|service)",
            "csa": r"(csa|member|customer|box|delivery|share|order)",
            "weather": r"(weather|rain|forecast|temperature|planting|conditions)",
            "financial": r"(money|cost|profit|revenue|expense|financial|budget)",
            "planting": r"(plant|sow|seed|transplant|succession|rotation)",
            "harvest": r"(harvest|pick|gather|mature|ready)",
            "planning": r"(plan|schedule|week|season|timing|when)"
        }
    
    def process_message(self, message: str) -> str:
        """
        Process incoming message and return appropriate response
        Optimized for quick agricultural decision-making
        """
        message_lower = message.lower().strip()
        
        # Remove common greetings and filler words
        message_clean = re.sub(r'\b(hi|hello|hey|good|morning|afternoon|evening)\b', '', message_lower)
        
        # Check for specific command patterns
        if self._match_pattern(message_clean, "daily_check"):
            return self._get_daily_status()
        
        elif self._match_pattern(message_clean, "weather"):
            return self._get_weather_response()
        
        elif self._match_pattern(message_clean, "livestock"):
            return self._get_livestock_response(message_clean)
        
        elif self._match_pattern(message_clean, "crops"):
            return self._get_crops_response(message_clean)
        
        elif self._match_pattern(message_clean, "equipment"):
            return self._get_equipment_response(message_clean)
        
        elif self._match_pattern(message_clean, "csa"):
            return self._get_csa_response(message_clean)
        
        elif self._match_pattern(message_clean, "financial"):
            return self._get_financial_response()
        
        elif self._match_pattern(message_clean, "planting"):
            return self._get_planting_response(message_clean)
        
        elif self._match_pattern(message_clean, "harvest"):
            return self._get_harvest_response(message_clean)
        
        elif self._match_pattern(message_clean, "planning"):
            return self._get_planning_response(message_clean)
        
        else:
            # Default to daily check for general inquiries
            return self._get_daily_status()
    
    def _match_pattern(self, message: str, pattern_key: str) -> bool:
        """Check if message matches a command pattern"""
        if pattern_key in self.command_patterns:
            return bool(re.search(self.command_patterns[pattern_key], message))
        return False
    
    def _get_daily_status(self) -> str:
        """Get comprehensive daily status report"""
        dashboard = self.farm_manager.get_daily_dashboard()
        
        response = f"🌾 **Cedar Ridge Farm - Daily Dashboard** 🌾\n"
        response += f"📅 {dashboard['date']} ({dashboard['day_of_week']}) - {dashboard['season'].title()}\n"
        response += f"🌤️ {dashboard['weather_summary']}\n\n"
        
        # Priorities
        if dashboard['priorities']['urgent']:
            response += "🔴 **URGENT:**\n"
            for item in dashboard['priorities']['urgent']:
                response += f"  • {item}\n"
            response += "\n"
        
        if dashboard['priorities']['important']:
            response += "🟡 **IMPORTANT:**\n"
            for item in dashboard['priorities']['important']:
                response += f"  • {item}\n"
            response += "\n"
        
        # Quick stats
        stats = dashboard['quick_stats']
        response += "📊 **Quick Stats:**\n"
        response += f"  🐄 Animals: {stats['total_animals']}\n"
        response += f"  🌱 Active Plantings: {stats['active_plantings']}\n"
        response += f"  🔧 Equipment Ready: {stats['equipment_operational']}/{stats['equipment_operational'] + len([e for e in self.farm_manager.equipment.equipment if e.status != 'operational'])}\n"
        response += f"  👥 CSA Members: {stats['active_csa_members']} (${stats['weekly_csa_value']:.0f}/week)\n\n"
        
        # Recommendations
        if dashboard['recommendations']:
            response += "💡 **Weather-Based Recommendations:**\n"
            for rec in dashboard['recommendations']:
                response += f"  • {rec}\n"
        
        return response
    
    def _get_weather_response(self) -> str:
        """Get weather-based operational guidance"""
        season = self.farm_manager._get_season(datetime.datetime.now())
        recommendations = self.farm_manager._get_weather_recommendations()
        
        response = f"🌤️ **Weather-Based Operational Guidance**\n\n"
        response += f"**Current Season:** {season.title()}\n"
        response += f"**Weather Summary:** {self.farm_manager._get_weather_summary()}\n\n"
        
        if recommendations:
            response += "**Operational Recommendations:**\n"
            for rec in recommendations:
                response += f"  • {rec}\n"
        else:
            response += "**Status:** Normal operations - no weather concerns\n"
        
        # Seasonal considerations
        if season == "spring":
            response += "\n**Spring Priorities:** Soil prep, early planting, livestock birthing\n"
        elif season == "summer":
            response += "\n**Summer Priorities:** Irrigation, pest management, hay making\n"
        elif season == "fall":
            response += "\n**Fall Priorities:** Harvest, preservation, winter prep\n"
        else:  # winter
            response += "\n**Winter Priorities:** Equipment maintenance, planning, infrastructure\n"
        
        return response
    
    def _get_livestock_response(self, message: str) -> str:
        """Get livestock-specific information and recommendations"""
        # Check for specific animal requests
        animal_match = re.search(r'\b([A-Z]\d+)\b', message.upper())
        if animal_match:
            animal_id = animal_match.group(1)
            check = self.farm_manager.quick_livestock_check(animal_id)
            if "error" not in check:
                animal = check["animal"]
                response = f"🐄 **Animal {animal_id} Status**\n"
                response += f"**Species:** {animal['species']} ({animal['breed']})\n"
                response += f"**Age:** {check['age_months']} months\n"
                response += f"**Health:** {animal['health_status']}\n"
                response += f"**Location:** {animal['pasture_location']}\n"
                if check['recent_health_issues']:
                    response += f"**Recent Issues:** {len(check['recent_health_issues'])} recorded\n"
                return response
        
        # General livestock overview
        check = self.farm_manager.quick_livestock_check()
        response = f"🐄 **Livestock Overview**\n\n"
        response += f"**Total Animals:** {check['total_animals']}\n"
        response += f"**Monthly Feed Cost:** ${check['monthly_feed_costs']:.0f}\n"
        response += f"**Daily Feed Average:** ${check['feed_daily_average']:.2f}\n"
        response += f"**Health Alerts:** {check['health_alerts']}\n"
        response += f"**Breeding Due This Week:** {check['breeding_due_this_week']}\n\n"
        
        # Inventory breakdown
        inventory = check['inventory_by_species']
        if inventory:
            response += "**Inventory by Species:**\n"
            for species, data in inventory.items():
                response += f"  • {species.title()}: {data['total']} head\n"
        
        return response
    
    def _get_crops_response(self, message: str) -> str:
        """Get crop-specific information and recommendations"""
        # Check for specific bed requests
        bed_match = re.search(r'\b(B\d+)\b', message.upper())
        if bed_match:
            bed_id = bed_match.group(1)
            check = self.farm_manager.quick_crop_check(bed_id)
            if "bed_info" in check:
                bed = check["bed_info"]
                response = f"🌱 **Bed {bed_id} Status**\n"
                response += f"**Size:** {bed['length_feet']}×{bed['width_feet']} ft\n"
                response += f"**Soil Quality:** {bed['soil_quality']}\n"
                response += f"**Drainage:** {bed['drainage']}\n"
                response += f"**Sun Exposure:** {bed['sun_exposure']}\n"
                response += f"**Current Plantings:** {check['current_plantings']}\n"
                if check['rotation_suggestions']:
                    response += f"**Rotation Suggestions:** {', '.join(check['rotation_suggestions'][:3])}\n"
                return response
        
        # General crop overview
        check = self.farm_manager.quick_crop_check()
        response = f"🌱 **Crop Overview**\n\n"
        response += f"**Harvests This Week:** {check['harvests_this_week']}\n"
        response += f"**Planting Windows Next Month:** {check['planting_windows_next_month']}\n"
        response += f"**Available Beds:** {check['available_beds']}\n"
        response += f"**Active Plantings:** {check['active_plantings']}\n"
        response += f"**Recent Harvests:** {check['recent_harvests']}\n\n"
        
        # Harvest forecast
        forecast = self.farm_manager.crops.get_harvest_forecast(7)
        if forecast:
            response += "**Upcoming Harvests (Next 7 Days):**\n"
            for harvest in forecast[:5]:  # Top 5
                days_until = harvest['days_until']
                response += f"  • {harvest['crop']} (bed {harvest['bed']}) - {days_until} days\n"
        
        return response
    
    def _get_equipment_response(self, message: str) -> str:
        """Get equipment-specific information and recommendations"""
        # Check for specific equipment requests
        equip_match = re.search(r'\b(E\d+)\b', message.upper())
        if equip_match:
            equip_id = equip_match.group(1)
            check = self.farm_manager.quick_equipment_check(equip_id)
            if "equipment" in check:
                equip = check["equipment"]
                response = f"🔧 **Equipment {equip_id} Status**\n"
                response += f"**Name:** {equip['name']}\n"
                response += f"**Category:** {equip['category']}\n"
                response += f"**Brand/Model:** {equip['brand']} {equip['model']}\n"
                response += f"**Status:** {equip['status']}\n"
                response += f"**Hours Used:** {equip['hours_used']:.0f}\n"
                response += f"**Last Service:** {equip['last_service_date']}\n"
                if check['upcoming_tasks']:
                    response += f"**Upcoming Tasks:** {len(check['upcoming_tasks'])}\n"
                return response
        
        # General equipment overview
        check = self.farm_manager.quick_equipment_check()
        response = f"🔧 **Equipment Overview**\n\n"
        response += f"**Total Equipment:** {check['total_equipment']}\n"
        response += f"**Operational:** {check['equipment_operational']}\n"
        response += f"**Needing Repair:** {check['equipment_needing_repair']}\n"
        response += f"**Upcoming Maintenance:** {check['upcoming_maintenance']}\n"
        response += f"**Total Value:** ${check['total_equipment_value']:,.0f}\n"
        response += f"**Average Age:** {check['average_age_years']:.1f} years\n\n"
        
        # Critical repairs
        critical_repairs = self.farm_manager.equipment.get_critical_repairs_needed()
        if critical_repairs:
            response += "**Critical Repairs Needed:**\n"
            for equip in critical_repairs[:3]:  # Top 3
                response += f"  • {equip.name} ({equip.equipment_id})\n"
        
        return response
    
    def _get_csa_response(self, message: str) -> str:
        """Get CSA-specific information and recommendations"""
        # Check for specific week requests
        week_match = re.search(r'(\d{4}-\d{2}-\d{2})', message)
        if week_match:
            week_date = week_match.group(1)
            check = self.farm_manager.quick_csa_check(week_date)
        else:
            check = self.farm_manager.quick_csa_check()
        
        response = f"👥 **CSA Overview**\n\n"
        response += f"**Active Members:** {check['active_members']}\n"
        response += f"**Weekly Value:** ${check['weekly_value']:.0f}\n"
        response += f"**Deliveries This Week:** {check['deliveries_this_week']}\n"
        response += f"**Payment Issues:** {check['payment_issues']}\n"
        response += f"**Harvest Plan Items:** {check['harvest_plan_items']}\n\n"
        
        # Payment status breakdown
        payment_summary = self.farm_manager.csa.get_payment_status_summary()
        response += "**Payment Status:**\n"
        breakdown = payment_summary['payment_breakdown']
        response += f"  • Paid: {breakdown['paid']}\n"
        response += f"  • Partial: {breakdown['partial']}\n"
        response += f"  • Unpaid: {breakdown['unpaid']}\n"
        response += f"  • Overdue: {breakdown['overdue']}\n"
        
        return response
    
    def _get_financial_response(self) -> str:
        """Get financial overview and recommendations"""
        overview = self.farm_manager.get_financial_overview(30)
        
        response = f"💰 **Monthly Financial Overview**\n\n"
        response += f"**Total Revenue:** ${overview['total_revenue']:,.0f}\n"
        response += f"**Total Expenses:** ${overview['total_expenses']:,.0f}\n"
        response += f"**Net Profit:** ${overview['net_profit']:,.0f}\n"
        response += f"**Profit Margin:** {overview['profit_margin']:.1f}%\n\n"
        
        # Expense breakdown
        expenses = overview['expense_breakdown']
        response += "**Expense Breakdown:**\n"
        response += f"  • Equipment Maintenance: ${expenses['equipment_maintenance']:,.0f}\n"
        response += f"  • Livestock Feed: ${expenses['livestock_feed']:,.0f}\n\n"
        
        # Revenue breakdown
        revenue = overview['revenue_breakdown']
        response += "**Revenue Breakdown:**\n"
        response += f"  • CSA Shares: ${revenue['csa_shares']:,.0f}\n"
        response += f"  • Crop Sales: ${revenue['crop_sales']:,.0f}\n"
        
        if overview['profit_margin'] < 10:
            response += f"\n⚠️ **Alert:** Low profit margin - review expenses and pricing\n"
        elif overview['profit_margin'] > 30:
            response += f"\n✅ **Good:** Healthy profit margin\n"
        
        return response
    
    def _get_planting_response(self, message: str) -> str:
        """Get planting-specific recommendations"""
        # Extract crop name
        crop_match = re.search(r'\b(tomato|lettuce|carrot|pepper|onion|potato|beans|herbs|squash|corn|cucumber)\b', message_lower := message.lower())
        
        if crop_match:
            crop_name = crop_match.group(1)
            decision = self.farm_manager.make_planting_decision(crop_name)
            
            response = f"🌱 **Planting Decision - {crop_name.title()}**\n\n"
            response += f"**Variety:** {decision['variety']}\n"
            response += f"**Days to Maturity:** {decision['days_to_maturity']}\n"
            response += f"**Weather Appropriate:** {'Yes' if decision['weather_appropriate'] else 'No'}\n"
            response += f"**CSA Demand:** {decision['estimated_csa_demand'].title()}\n"
            response += f"**Recommended Bed:** {decision['recommended_bed']}\n\n"
            
            if decision['succession_schedule']:
                response += "**Next Succession Plantings:**\n"
                for planting in decision['succession_schedule'][:3]:
                    response += f"  • {planting['plant_date']} → Harvest {planting['harvest_date']}\n"
            
            response += f"\n**Recommendation:** {decision['recommendation']}\n"
            return response
        
        # General planting guidance
        planting_schedule = self.farm_manager.crops.get_planting_schedule(4)
        available_beds = self.farm_manager.crops.get_available_beds()
        
        response = f"🌱 **Planting Overview**\n\n"
        response += f"**Planting Windows Next Month:** {len(planting_schedule)}\n"
        response += f"**Available Beds:** {len(available_beds)}\n\n"
        
        if planting_schedule:
            response += "**Upcoming Planting Opportunities:**\n"
            for planting in planting_schedule[:5]:
                response += f"  • {planting['crop']} - {planting['plant_date']}\n"
        
        return response
    
    def _get_harvest_response(self, message: str) -> str:
        """Get harvest-specific information"""
        harvest_forecast = self.farm_manager.crops.get_harvest_forecast(14)
        
        response = f"🌾 **Harvest Overview**\n\n"
        response += f"**Harvests Next 2 Weeks:** {len(harvest_forecast)}\n\n"
        
        if harvest_forecast:
            response += "**Upcoming Harvests:**\n"
            for harvest in harvest_forecast:
                days_until = harvest['days_until']
                urgency = "🔴" if days_until <= 2 else "🟡" if days_until <= 7 else "🟢"
                response += f"  {urgency} {harvest['crop']} (bed {harvest['bed']}) - {days_until} days\n"
        
        # CSA harvest requirements
        csa_harvest = self.farm_manager.csa.get_weekly_harvest_plan(
            datetime.datetime.now().strftime("%Y-%m-%d")
        )
        response += f"\n**CSA Harvest Needs This Week:**\n"
        response += f"  • Members: {csa_harvest['member_count']}\n"
        response += f"  • Items: {len(csa_harvest['harvest_plan'])}\n"
        
        return response
    
    def _get_planning_response(self, message: str) -> str:
        """Get planning and scheduling information"""
        weekly_plan = self.farm_manager.generate_weekly_plan()
        
        response = f"📅 **Weekly Plan** ({weekly_plan['week_start']})\n\n"
        
        # Livestock tasks
        if weekly_plan['livestock_tasks']:
            response += "🐄 **Livestock Tasks:**\n"
            for task in weekly_plan['livestock_tasks'][:5]:
                response += f"  • {task}\n"
            response += "\n"
        
        # Crop tasks
        if weekly_plan['crop_tasks']:
            response += "🌱 **Crop Tasks:**\n"
            for task in weekly_plan['crop_tasks'][:5]:
                response += f"  • {task}\n"
            response += "\n"
        
        # Equipment tasks
        if weekly_plan['equipment_tasks']:
            response += "🔧 **Equipment Tasks:**\n"
            for task in weekly_plan['equipment_tasks'][:5]:
                response += f"  • {task}\n"
            response += "\n"
        
        # CSA tasks
        if weekly_plan['csa_tasks']:
            response += "👥 **CSA Tasks:**\n"
            for task in weekly_plan['csa_tasks']:
                response += f"  • {task}\n"
        
        return response

# Global agent instance
farm_agent = CedarRidgeFarmAgent()

def handle_farm_query(message: str) -> str:
    """
    Main entry point for farm queries
    Usage: handle_farm_query("How are the animals today?")
    """
    try:
        return farm_agent.process_message(message)
    except Exception as e:
        return f"Farm system error: {str(e)}. Please check system status."

# Quick test functions
def test_farm_agent():
    """Test the farm agent with sample queries"""
    test_queries = [
        "Good morning, what's the status?",
        "How are the animals?",
        "Show me crop status",
        "Equipment overview",
        "CSA members this week",
        "Should I plant tomatoes?",
        "What's ready to harvest?",
        "Weekly plan",
        "Financial overview",
        "Weather conditions"
    ]
    
    print("=== Testing Cedar Ridge Farm Agent ===\n")
    
    for query in test_queries:
        print(f"Query: {query}")
        print(f"Response: {handle_farm_query(query)}")
        print("-" * 50 + "\n")

if __name__ == "__main__":
    # Test the agent
    test_farm_agent()
    
    # Interactive mode
    print("=== Interactive Mode ===")
    print("Ask me anything about Cedar Ridge Farm operations!")
    print("Type 'quit' to exit\n")
    
    while True:
        user_input = input("> ").strip()
        if user_input.lower() in ['quit', 'exit', 'bye']:
            break
        if user_input:
            print(handle_farm_query(user_input))
            print()