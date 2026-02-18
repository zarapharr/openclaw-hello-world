#!/usr/bin/env python3
"""
Cedar Ridge Farm Business Manager - Setup Script
Initializes all systems and creates sample data for testing
"""

import os
import sys
from pathlib import Path

def setup_farm_manager():
    """Set up the complete farm management system"""
    print("🌾 Setting up Cedar Ridge Farm Business Manager...")
    
    # Create data directory
    data_dir = Path("farm_data")
    data_dir.mkdir(exist_ok=True)
    
    # Import all systems
    try:
        from livestock_system import LivestockManager, Animal, HealthRecord, BreedingRecord, FeedRecord
        from crop_system import CropManager, Crop, PlantingRecord, BedRecord, HarvestRecord
        from equipment_system import EquipmentManager, Equipment, MaintenanceRecord
        from csa_system import CSAManager, CSAMember, OrderItem
        from farm_manager import CedarRidgeFarmManager
        from cedar_ridge_agent import CedarRidgeFarmAgent, handle_farm_query
        
        print("✅ All systems imported successfully")
        
        # Initialize managers
        livestock_mgr = LivestockManager()
        crop_mgr = CropManager()
        equipment_mgr = EquipmentManager()
        csa_mgr = CSAManager()
        farm_mgr = CedarRidgeFarmManager()
        
        print("✅ All managers initialized")
        
        # Create sample data
        print("\n🌱 Creating sample farm data...")
        
        # Sample livestock
        sample_cow = Animal(
            animal_id="C001", species="cattle", breed="Angus", sex="F",
            birth_date="2022-03-15", tag_number="C001", pasture_location="North Pasture",
            health_status="good", notes="Main breeding cow"
        )
        livestock_mgr.add_animal(sample_cow)
        
        # Sample crops
        sample_tomato = Crop(
            crop_id="T001", name="Tomato", variety="Cherokee Purple",
            family="nightshade", days_to_maturity=75, planting_depth=0.25,
            spacing_inches=24, row_spacing_inches=36, succession_weeks=3,
            frost_tolerance="tender", heat_tolerance="warm", soil_temp_min=60,
            notes="Heirloom variety, indeterminate"
        )
        crop_mgr.add_crop(sample_tomato)
        
        # Sample equipment
        sample_tractor = Equipment(
            equipment_id="E001", name="Farm Tractor", category="tractor",
            brand="John Deere", model="3025E", year_purchased=2020,
            purchase_price=25000.0, location="Equipment Shed", status="operational",
            hours_used=850.0, next_service_date="2024-03-15"
        )
        equipment_mgr.add_equipment(sample_tractor)
        
        # Sample CSA member
        sample_member = CSAMember(
            member_id="M001", first_name="John", last_name="Smith",
            email="john@email.com", phone="555-0101", address="123 Farm Lane",
            share_type="full", share_size="medium", weekly_price=25.0,
            start_date="2024-05-01", end_date="2024-10-31",
            payment_status="paid", delivery_method="pickup"
        )
        csa_mgr.add_member(sample_member)
        
        print("✅ Sample data created")
        
        # Test the system
        print("\n🧪 Testing system integration...")
        
        # Test daily dashboard
        dashboard = farm_mgr.get_daily_dashboard()
        print(f"✅ Daily dashboard: {len(dashboard['priorities'])} priority categories")
        
        # Test agent
        agent = CedarRidgeFarmAgent()
        test_response = handle_farm_query("What's the status?")
        print(f"✅ Agent response length: {len(test_response)} characters")
        
        print("\n🎉 Cedar Ridge Farm Business Manager setup complete!")
        print("\n📋 Quick Start Commands:")
        print("  • Daily status: 'What's the status?' or 'Morning report'")
        print("  • Livestock: 'How are the animals?' or 'Show cattle'")
        print("  • Crops: 'Crop status' or 'Ready to harvest?'")
        print("  • Equipment: 'Equipment overview' or 'Maintenance needed'")
        print("  • CSA: 'CSA members' or 'This week's deliveries'")
        print("  • Planting: 'Should I plant tomatoes?' or 'Planting schedule'")
        print("  • Financial: 'Financial overview' or 'Profit this month'")
        print("\n🌾 Happy farming!")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Setup error: {e}")
        return False

def main():
    """Main setup function"""
    print("🚜 Cedar Ridge Farm Business Manager Setup")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 7):
        print("❌ Python 3.7+ required")
        return False
    
    # Run setup
    success = setup_farm_manager()
    
    if success:
        print("\n✅ Setup completed successfully!")
        print("You can now use the farm manager by importing:")
        print("  from cedar_ridge_agent import handle_farm_query")
        print("  print(handle_farm_query('What's the status?'))")
    else:
        print("\n❌ Setup failed - check error messages above")
    
    return success

if __name__ == "__main__":
    main()