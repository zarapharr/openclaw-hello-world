# Cedar Ridge Farm Business Manager

A comprehensive agricultural business management system designed for small-to-medium sustainable farms. Optimized for fast decision-making in field conditions with integrated livestock, crop, equipment, and CSA management.

## 🌾 Features

### Core Management Systems
- **Livestock Management**: Health tracking, breeding cycles, feed optimization, pasture rotation
- **Crop Planning**: Succession planting, harvest scheduling, bed management, rotation suggestions  
- **Equipment Maintenance**: Preventive schedules, repair tracking, cost analysis, seasonal prep
- **CSA Operations**: Member management, weekly box planning, delivery logistics, payment tracking

### Decision Support
- **Daily Dashboard**: Weather-aware operational priorities and quick stats
- **Quick Checks**: Instant status on animals, crops, equipment, and CSA members
- **Planting Decisions**: Integrated weather, market demand, and rotation recommendations
- **Harvest Forecasting**: Upcoming harvests with urgency indicators
- **Financial Overview**: Revenue, expenses, and profitability tracking

### Agricultural Intelligence
- **Seasonal Awareness**: Context-aware recommendations based on time of year
- **Weather Integration**: Operational guidance based on weather conditions
- **Market Demand**: CSA demand estimation for planting decisions
- **Risk Management**: Early warning systems for health, maintenance, and timing issues

## 🚀 Quick Start

### Setup
```bash
python setup_cedar_ridge.py
```

### Basic Usage
```python
from cedar_ridge_agent import handle_farm_query

# Get daily status
print(handle_farm_query("Good morning, what's the status?"))

# Check specific areas
print(handle_farm_query("How are the animals?"))
print(handle_farm_query("Crop status"))
print(handle_farm_query("Equipment overview"))
print(handle_farm_query("CSA members this week"))

# Make decisions
print(handle_farm_query("Should I plant tomatoes?"))
print(handle_farm_query("What's ready to harvest?"))

# Get planning info
print(handle_farm_query("Weekly plan"))
print(handle_farm_query("Financial overview"))
```

## 📋 Natural Language Commands

### Daily Operations
- "Daily status" / "Morning report" / "What's the status?"
- "Weather conditions" / "Forecast for planting"

### Livestock Management
- "Animal status" / "How are the cattle?"
- "Show me animal C001" (specific animal)
- "Livestock overview" / "Breeding schedule"

### Crop Management  
- "Crop status" / "Ready to harvest?"
- "Planting schedule" / "Should I plant lettuce?"
- "Bed B001 status" (specific bed)
- "Harvest forecast" / "What's mature?"

### Equipment Management
- "Equipment overview" / "Maintenance needed"
- "Show me tractor E001" (specific equipment)
- "Service schedule" / "Repair status"

### CSA Operations
- "CSA members" / "This week's deliveries"
- "Payment status" / "Member feedback"
- "Weekly boxes" / "Delivery schedule"

### Financial & Planning
- "Financial overview" / "Profit this month"
- "Weekly plan" / "Seasonal schedule"

## 🗂️ Data Structure

All data is stored in JSON format in the `farm_data/` directory:

- `animals.json` - Individual animal records
- `health_records.json` - Health and treatment history
- `breeding_records.json` - Breeding and birth records
- `feed_records.json` - Feed usage and costs
- `crops.json` - Crop varieties and specifications
- `plantings.json` - Planting records and schedules
- `beds.json` - Garden bed information
- `harvests.json` - Harvest records and yields
- `equipment.json` - Equipment inventory
- `maintenance_records.json` - Service and repair history
- `seasonal_tasks.json` - Seasonal maintenance schedules
- `csa_members.json` - Member information
- `weekly_boxes.json` - Box contents and delivery records
- `order_items.json` - Available products and pricing

## 🎯 Optimization Features

### Speed-First Design
- **Quick Calculations**: Feed costs, medication dosages, planting dates
- **Rapid Problem-Solving**: Animal health issues, equipment breakdowns
- **Fast Scheduling**: Daily task prioritization, labor allocation

### Weather-Aware Operations
- **Weather Windows**: Optimal timing for planting, harvesting, field work
- **Seasonal Adjustments**: Recommendations shift with seasons
- **Risk Alerts**: Early warnings for weather-related issues

### Agricultural Common Sense
- **Rotation Logic**: Automatic crop rotation suggestions
- **Succession Planting**: Automated succession schedules
- **Market Timing**: CSA demand integration with planting decisions

## 🔧 Customization

### Adding New Crops
```python
from crop_system import Crop

new_crop = Crop(
    crop_id="B001", name="Beans", variety="Provider",
    family="legume", days_to_maturity=50, planting_depth=1.0,
    spacing_inches=4, row_spacing_inches=18, succession_weeks=3,
    frost_tolerance="tender", heat_tolerance="warm", soil_temp_min=60
)
self.farm_manager.crops.add_crop(new_crop)
```

### Adding Equipment
```python
from equipment_system import Equipment

new_equipment = Equipment(
    equipment_id="M001", name="Mower", category="implement",
    brand="Bush Hog", model="SQ720", year_purchased=2021,
    purchase_price=3500.0, status="operational"
)
self.farm_manager.equipment.add_equipment(new_equipment)
```

### Custom Commands
Extend the `command_patterns` dictionary in `cedar_ridge_agent.py` to add new natural language patterns.

## 📱 Mobile Optimization

The system is designed for field use:
- **Glove-Friendly**: Large buttons and simple inputs
- **Offline Capability**: All data stored locally
- **Quick Entry**: Minimal typing, maximum dropdowns
- **Voice Commands**: Natural language processing for hands-free operation

## 🧪 Testing

Run the test suite:
```bash
python cedar_ridge_agent.py
```

This will test all major functions with sample data.

## 📈 Performance Metrics

The system tracks:
- **Time Saved**: Reduced administrative overhead
- **Decision Speed**: Faster operational choices
- **Profitability**: Enterprise-specific profit analysis
- **Efficiency**: Labor and resource optimization

## 🔒 Data Security

- **Local Storage**: All data stored locally, no cloud dependency
- **Backup System**: Manual export/import capabilities
- **Privacy**: No external data sharing

## 🆘 Support

Common issues:
- **Import Errors**: Ensure all Python files are in the same directory
- **Data Issues**: Check JSON file formatting in `farm_data/`
- **Permission Errors**: Ensure write access to `farm_data/` directory

## 🌱 Farm-Specific Optimizations

### For Small Farms
- **Labor Efficiency**: Minimize record-keeping time
- **Multi-Enterprise**: Integrated livestock, crops, and CSA
- **Seasonal Focus**: Weather and timing prioritization

### For Sustainable Operations
- **Rotation Management**: Automatic crop rotation tracking
- **Soil Health**: Bed quality monitoring
- **Integrated Systems**: Livestock-crop integration

### For CSA Operations
- **Member Management**: Automated box planning
- **Harvest Coordination**: Demand-driven harvest scheduling
- **Customer Communication**: Delivery and payment tracking

---

**Cedar Ridge Farm Business Manager** - Making small farms more efficient, profitable, and sustainable through intelligent agricultural management.