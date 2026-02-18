#!/usr/bin/env python3
"""
Database Setup for Mission Control Dashboard
Creates all necessary tables for comprehensive monitoring
"""

import sqlite3
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict

logger = logging.getLogger(__name__)

class MissionControlDatabase:
    """Database setup and management for Mission Control"""
    
    def __init__(self, db_path: str = "model_optimization.db"):
        self.db_path = db_path
        
    def setup_database(self):
        """Create all necessary tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Agent Activity Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS agent_activity (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    agent_id TEXT NOT NULL,
                    agent_name TEXT NOT NULL,
                    status TEXT NOT NULL,
                    current_task TEXT,
                    task_start_time TIMESTAMP,
                    success_rate REAL DEFAULT 0.0,
                    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    cost REAL DEFAULT 0.0,
                    tasks_completed INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Project Tracking Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS project_tracking (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_name TEXT NOT NULL UNIQUE,
                    status TEXT NOT NULL,
                    progress_percentage REAL DEFAULT 0.0,
                    last_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    next_milestone TEXT,
                    issues_count INTEGER DEFAULT 0,
                    completion_estimate TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Security Events Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS security_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    description TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    source_ip TEXT,
                    user_agent TEXT,
                    resolution_status TEXT DEFAULT 'open'
                )
            ''')
            
            # IP Protection Status Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS ip_protection_status (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    protection_type TEXT NOT NULL UNIQUE,
                    status TEXT NOT NULL,
                    last_check TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    issues_found INTEGER DEFAULT 0,
                    details TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Revenue Activities Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS revenue_activities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    activity_type TEXT NOT NULL,
                    revenue_generated REAL DEFAULT 0.0,
                    cost_incurred REAL DEFAULT 0.0,
                    profit REAL GENERATED ALWAYS AS (revenue_generated - cost_incurred),
                    status TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    customer_id TEXT,
                    notes TEXT
                )
            ''')
            
            # Briefing History Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS briefing_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    briefing_type TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    content TEXT NOT NULL,
                    delivery_status TEXT DEFAULT 'generated',
                    recipient_count INTEGER DEFAULT 0,
                    error_message TEXT
                )
            ''')
            
            # System Health Metrics Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_health_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    metric_name TEXT NOT NULL,
                    metric_value REAL NOT NULL,
                    metric_unit TEXT,
                    threshold_warning REAL,
                    threshold_critical REAL,
                    status TEXT GENERATED ALWAYS AS (
                        CASE 
                            WHEN threshold_critical IS NOT NULL AND metric_value >= threshold_critical THEN 'critical'
                            WHEN threshold_warning IS NOT NULL AND metric_value >= threshold_warning THEN 'warning'
                            ELSE 'normal'
                        END
                    ),
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Performance Metrics Table (extends existing usage_stats)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS performance_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    metric_type TEXT NOT NULL,
                    model_name TEXT,
                    value REAL NOT NULL,
                    unit TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (model_name) REFERENCES usage_stats(model_name)
                )
            ''')
            
            # Insert default data
            self._insert_default_data(cursor)
            
            conn.commit()
            print("✅ Mission Control database setup completed successfully!")
            
        except Exception as e:
            conn.rollback()
            print(f"❌ Error setting up database: {e}")
            raise
        finally:
            conn.close()
    
    def _insert_default_data(self, cursor):
        """Insert default data for testing"""
        
        # Default agent activity data
        default_agents = [
            ('agent_001', 'Email Agent', 'working', 'Sending newsletters', datetime.now(), 0.96, datetime.now(), 15.50, 12),
            ('agent_002', 'Research Agent', 'working', 'Market analysis', datetime.now(), 0.92, datetime.now(), 12.25, 8),
            ('agent_003', 'Content Agent', 'idle', None, None, 0.89, datetime.now(), 8.75, 5),
            ('agent_004', 'Monitoring Agent', 'working', 'System monitoring', datetime.now(), 0.98, datetime.now(), 5.00, 20),
            ('agent_005', 'Budget Agent', 'working', 'Cost optimization', datetime.now(), 0.95, datetime.now(), 18.00, 15),
        ]
        
        cursor.execute('SELECT COUNT(*) FROM agent_activity')
        if cursor.fetchone()[0] == 0:
            cursor.executemany('''
                INSERT INTO agent_activity (agent_id, agent_name, status, current_task, task_start_time, success_rate, last_activity, cost, tasks_completed)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', default_agents)
            print("🤖 Default agent activity data inserted")
        
        # Default project data
        default_projects = [
            ('BodyPulse Morning Brief', 'active', 85.0, datetime.now(), 'Email delivery optimization', 2, '2 weeks'),
            ('Newsletter System', 'active', 92.0, datetime.now(), 'Automated scheduling', 0, '1 week'),
            ('Mission Control Dashboard', 'active', 78.0, datetime.now(), 'Real-time monitoring', 1, '3 days'),
            ('Budget Optimization', 'active', 65.0, datetime.now(), 'Cost reduction analysis', 3, '1 week'),
        ]
        
        cursor.execute('SELECT COUNT(*) FROM project_tracking')
        if cursor.fetchone()[0] == 0:
            cursor.executemany('''
                INSERT INTO project_tracking (project_name, status, progress_percentage, last_update, next_milestone, issues_count, completion_estimate)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', default_projects)
            print("📋 Default project data inserted")
        
        # Default IP protection data
        default_ip_protection = [
            ('DDoS Protection', 'active', datetime.now(), 0, 'CloudFlare active'),
            ('Rate Limiting', 'active', datetime.now(), 0, 'API limits configured'),
            ('Content Filtering', 'active', datetime.now(), 0, 'WAF rules active'),
            ('IP Whitelisting', 'active', datetime.now(), 0, 'Admin IPs whitelisted'),
        ]
        
        cursor.execute('SELECT COUNT(*) FROM ip_protection_status')
        if cursor.fetchone()[0] == 0:
            cursor.executemany('''
                INSERT INTO ip_protection_status (protection_type, status, last_check, issues_found, details)
                VALUES (?, ?, ?, ?, ?)
            ''', default_ip_protection)
            print("🔒 Default IP protection data inserted")
        
        # Default revenue data
        default_revenue = [
            ('newsletter_delivery', 1250.00, 150.00, 'completed', datetime.now(), 'Customer #001', '15 newsletter deliveries'),
            ('consulting_lead', 750.00, 50.00, 'completed', datetime.now(), 'Customer #002', 'Strategy consultation'),
            ('newsletter_delivery', 800.00, 120.00, 'completed', datetime.now() - timedelta(days=1), 'Customer #003', '10 newsletter deliveries'),
        ]
        
        cursor.execute('SELECT COUNT(*) FROM revenue_activities')
        if cursor.fetchone()[0] == 0:
            cursor.executemany('''
                INSERT INTO revenue_activities (activity_type, revenue_generated, cost_incurred, status, timestamp, customer_id, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', default_revenue)
            print("💵 Default revenue data inserted")
        
        # Default system health metrics
        default_metrics = [
            ('cpu_usage', 45.2, 'percent', 70.0, 85.0),
            ('memory_usage', 62.1, 'percent', 75.0, 90.0),
            ('disk_space', 78.5, 'percent', 80.0, 90.0),
            ('response_time', 1.8, 'seconds', 3.0, 5.0),
            ('error_rate', 2.1, 'percent', 5.0, 10.0),
        ]
        
        cursor.execute('SELECT COUNT(*) FROM system_health_metrics')
        if cursor.fetchone()[0] == 0:
            cursor.executemany('''
                INSERT INTO system_health_metrics (metric_name, metric_value, metric_unit, threshold_warning, threshold_critical)
                VALUES (?, ?, ?, ?, ?)
            ''', default_metrics)
            print("📊 Default system health metrics inserted")
    
    def verify_database(self) -> bool:
        """Verify database setup"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        required_tables = [
            'agent_activity', 'project_tracking', 'security_events',
            'ip_protection_status', 'revenue_activities', 'briefing_history',
            'system_health_metrics', 'performance_metrics'
        ]
        
        try:
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            existing_tables = [row[0] for row in cursor.fetchall()]
            
            missing_tables = [table for table in required_tables if table not in existing_tables]
            
            if missing_tables:
                print(f"❌ Missing tables: {missing_tables}")
                return False
            
            # Check for data
            cursor.execute('SELECT COUNT(*) FROM agent_activity')
            agent_count = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM project_tracking')
            project_count = cursor.fetchone()[0]
            
            print(f"✅ Database verification passed")
            print(f"   - Agent records: {agent_count}")
            print(f"   - Project records: {project_count}")
            print(f"   - All required tables present")
            
            return True
            
        except Exception as e:
            print(f"❌ Database verification failed: {e}")
            return False
        finally:
            conn.close()
    
    def get_database_stats(self) -> Dict:
        """Get database statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        stats = {}
        
        try:
            tables = [
                'agent_activity', 'project_tracking', 'security_events',
                'ip_protection_status', 'revenue_activities', 'briefing_history',
                'system_health_metrics', 'performance_metrics'
            ]
            
            for table in tables:
                cursor.execute(f'SELECT COUNT(*) FROM {table}')
                stats[table] = cursor.fetchone()[0]
            
            # Get latest timestamps
            cursor.execute('SELECT MAX(last_activity) FROM agent_activity')
            latest_agent = cursor.fetchone()[0]
            
            cursor.execute('SELECT MAX(last_update) FROM project_tracking')
            latest_project = cursor.fetchone()[0]
            
            stats['latest_agent_activity'] = latest_agent
            stats['latest_project_update'] = latest_project
            
        except Exception as e:
            print(f"❌ Error getting database stats: {e}")
        finally:
            conn.close()
        
        return stats

def main():
    """Main function for database setup"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Mission Control Database Setup')
    parser.add_argument('--verify', action='store_true', help='Verify database setup')
    parser.add_argument('--stats', action='store_true', help='Show database statistics')
    parser.add_argument('--force-reset', action='store_true', help='Reset database (DANGEROUS)')
    
    args = parser.parse_args()
    
    db = MissionControlDatabase()
    
    if args.verify:
        success = db.verify_database()
        exit(0 if success else 1)
    elif args.stats:
        stats = db.get_database_stats()
        print("📊 Database Statistics:")
        for table, count in stats.items():
            print(f"  {table}: {count}")
    else:
        print("🔧 Setting up Mission Control database...")
        db.setup_database()
        print("✅ Database setup completed!")

if __name__ == "__main__":
    main()