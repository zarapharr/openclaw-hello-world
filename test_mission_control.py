#!/usr/bin/env python3
"""
Test script for Mission Control Dashboard components
"""

import sys
import os
from pathlib import Path

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_budget_monitor():
    """Test budget monitoring system"""
    print("🧪 Testing Budget Monitor...")
    try:
        from budget_monitor import BudgetMonitor
        
        monitor = BudgetMonitor()
        usage = monitor.get_current_usage()
        forecast = monitor.get_budget_forecast()
        efficiency = monitor.get_cost_efficiency_metrics()
        
        print(f"✅ Budget Monitor working")
        print(f"   Weekly usage: ${usage['total_cost']:.2f}")
        print(f"   Utilization: {usage['budget_utilization']:.1f}%")
        print(f"   Risk level: {forecast['risk_level']}")
        
        return True
    except Exception as e:
        print(f"❌ Budget Monitor failed: {e}")
        return False

def test_performance_dashboard():
    """Test performance dashboard"""
    print("🧪 Testing Performance Dashboard...")
    try:
        from performance_dashboard import PerformanceDashboard
        
        dashboard = PerformanceDashboard()
        results = dashboard.generate_all_dashboards()
        
        if results:
            print(f"✅ Performance Dashboard working")
            print(f"   Charts generated: {len(results['charts'])}")
            print(f"   Report generated: {results['report']}")
            return True
        else:
            print("⚠️ Performance Dashboard generated no results")
            return False
            
    except Exception as e:
        print(f"❌ Performance Dashboard failed: {e}")
        return False

def test_briefing_system():
    """Test briefing system"""
    print("🧪 Testing Briefing System...")
    try:
        from daily_briefing_system import DailyBriefingSystem
        
        system = DailyBriefingSystem()
        briefing_content = system.generate_briefing_content('morning')
        formatted_briefing = system.format_briefing(briefing_content, 'morning')
        
        print(f"✅ Briefing System working")
        print(f"   Briefing title: {briefing_content.title}")
        print(f"   Priority alerts: {len(briefing_content.priority_alerts)}")
        
        # Save test briefing
        briefings_dir = Path("dashboard_outputs/briefings")
        briefings_dir.mkdir(parents=True, exist_ok=True)
        
        test_file = briefings_dir / "test_briefing.md"
        with open(test_file, 'w') as f:
            f.write(formatted_briefing)
        
        print(f"   Test briefing saved: {test_file}")
        return True
        
    except Exception as e:
        print(f"❌ Briefing System failed: {e}")
        return False

def test_database():
    """Test database connectivity"""
    print("🧪 Testing Database...")
    try:
        import sqlite3
        
        conn = sqlite3.connect("model_optimization.db")
        cursor = conn.cursor()
        
        # Check tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        expected_tables = [
            'agent_activity', 'project_tracking', 'security_events',
            'ip_protection_status', 'revenue_activities'
        ]
        
        missing_tables = [table for table in expected_tables if table not in tables]
        
        if not missing_tables:
            print(f"✅ Database working")
            print(f"   Tables found: {len(tables)}")
            
            # Check data
            cursor.execute('SELECT COUNT(*) FROM agent_activity')
            agent_count = cursor.fetchone()[0]
            print(f"   Agent records: {agent_count}")
            
            conn.close()
            return True
        else:
            print(f"❌ Missing tables: {missing_tables}")
            conn.close()
            return False
            
    except Exception as e:
        print(f"❌ Database failed: {e}")
        return False

def test_dashboard_components():
    """Test dashboard data retrieval"""
    print("🧪 Testing Dashboard Components...")
    try:
        from budget_monitor import BudgetMonitor
        from datetime import datetime
        
        monitor = BudgetMonitor()
        
        # Test all dashboard components
        budget_status = monitor.get_current_usage()
        forecast = monitor.get_budget_forecast()
        efficiency = monitor.get_cost_efficiency_metrics()
        
        print(f"✅ Dashboard Components working")
        print(f"   Budget utilization: {budget_status['budget_utilization']:.1f}%")
        print(f"   Forecast risk: {forecast['risk_level']}")
        print(f"   Efficiency metrics: {len(efficiency)} models")
        
        return True
        
    except Exception as e:
        print(f"❌ Dashboard Components failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Mission Control Component Tests")
    print("=" * 50)
    
    tests = [
        ("Database", test_database),
        ("Budget Monitor", test_budget_monitor),
        ("Performance Dashboard", test_performance_dashboard),
        ("Briefing System", test_briefing_system),
        ("Dashboard Components", test_dashboard_components),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ {test_name} crashed: {e}")
            results[test_name] = False
        print()
    
    # Summary
    print("📊 Test Results Summary:")
    print("=" * 50)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, passed_test in results.items():
        status = "✅ PASS" if passed_test else "❌ FAIL"
        print(f"{status} {test_name}")
    
    print("=" * 50)
    print(f"Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Mission Control is ready to launch.")
        return 0
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
        return 1

if __name__ == "__main__":
    sys.exit(main())