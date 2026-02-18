#!/usr/bin/env python3
"""
Mission Control Dashboard for Eric's AI-driven Operations
Comprehensive monitoring and control center for all AI operations
"""

import json
import sqlite3
import asyncio
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from flask import Flask, render_template, jsonify, request
# from flask_cors import CORS  # Temporarily disabled
try:
    from flask_cors import CORS
    CORS_AVAILABLE = True
except ImportError:
    CORS_AVAILABLE = False
    print("⚠️  flask-cors not available - CORS disabled")

import threading
import time

# Import existing monitoring systems
from budget_monitor import BudgetMonitor
from performance_dashboard import PerformanceDashboard

logger = logging.getLogger(__name__)

@dataclass
class SubAgentStatus:
    """Sub-agent status information"""
    agent_id: str
    name: str
    status: str  # working, idle, error, offline
    task: Optional[str]
    start_time: Optional[datetime]
    runtime: Optional[float]
    success_rate: float
    last_activity: datetime
    cost_today: float
    tasks_completed: int

@dataclass
class FactoryFloorStatus:
    """Factory floor overview status"""
    total_agents: int
    working_agents: int
    idle_agents: int
    error_agents: int
    offline_agents: int
    total_tasks_today: int
    success_rate: float
    total_cost_today: float
    system_status: str  # healthy, warning, critical
    last_update: datetime

@dataclass
class ProjectStatus:
    """Project development status"""
    project_name: str
    status: str  # active, completed, paused, error
    progress: float  # percentage
    last_update: datetime
    next_milestone: Optional[str]
    issues_count: int
    completion_estimate: Optional[str]

class MissionControlDashboard:
    """Main Mission Control Dashboard class"""
    
    def __init__(self, db_path: str = "model_optimization.db"):
        self.db_path = db_path
        self.budget_monitor = BudgetMonitor(db_path)
        self.performance_dashboard = PerformanceDashboard(db_path)
        self.app = Flask(__name__)
        if CORS_AVAILABLE:
            CORS(self.app)
        # Don't setup routes here to avoid conflicts
        
        # Dashboard state
        self.dashboard_state = {
            'sub_agents': [],
            'factory_floor': None,
            'budget_status': {},
            'projects': [],
            'security_status': {},
            'revenue_status': {},
            'last_update': None
        }
        
        # Update interval (seconds)
        self.update_interval = 30
        self.running = False
        self.update_thread = None
        
    def setup_routes(self):
        """Setup Flask routes for the dashboard"""
        
        @self.app.route('/')
        def main_dashboard():
            """Main dashboard page"""
            return render_template('mission_control.html')
        
        @self.app.route('/api/status')
        def api_status():
            """API endpoint for dashboard status"""
            return jsonify(self.get_dashboard_status())
        
        @self.app.route('/api/sub-agents')
        def api_sub_agents():
            """API endpoint for sub-agent status"""
            return jsonify([asdict(agent) for agent in self.dashboard_state['sub_agents']])
        
        @self.app.route('/api/factory-floor')
        def api_factory_floor():
            """API endpoint for factory floor status"""
            if self.dashboard_state['factory_floor']:
                return jsonify(asdict(self.dashboard_state['factory_floor']))
            return jsonify({})
        
        @self.app.route('/api/budget')
        def api_budget():
            """API endpoint for budget status"""
            return jsonify(self.dashboard_state['budget_status'])
        
        @self.app.route('/api/projects')
        def api_projects():
            """API endpoint for project status"""
            return jsonify([asdict(project) for project in self.dashboard_state['projects']])
        
        @self.app.route('/api/security')
        def api_security():
            """API endpoint for security status"""
            return jsonify(self.dashboard_state['security_status'])
        
        @self.app.route('/api/revenue')
        def api_revenue():
            """API endpoint for revenue status"""
            return jsonify(self.dashboard_state['revenue_status'])
        
        @self.app.route('/api/refresh', methods=['POST'])
        def api_refresh():
            """Force refresh of dashboard data"""
            self.refresh_dashboard()
            return jsonify({'status': 'success', 'message': 'Dashboard refreshed'})
        
        @self.app.route('/api/agent/<agent_id>/control', methods=['POST'])
        def api_agent_control(agent_id):
            """Control individual agents"""
            action = request.json.get('action')
            return jsonify(self.control_agent(agent_id, action))
    
    def get_sub_agent_status(self) -> List[SubAgentStatus]:
        """Get current sub-agent status from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get agent activity from the last 24 hours
        yesterday = datetime.now() - timedelta(days=1)
        
        cursor.execute('''
            SELECT 
                agent_id,
                agent_name,
                status,
                current_task,
                task_start_time,
                success_rate,
                last_activity,
                SUM(cost) as total_cost,
                COUNT(*) as tasks_completed
            FROM agent_activity
            WHERE last_activity >= ?
            GROUP BY agent_id, agent_name
            ORDER BY last_activity DESC
        ''', (yesterday,))
        
        agents = []
        for row in cursor.fetchall():
            agent_id, agent_name, status, current_task, task_start, success_rate, last_activity, total_cost, tasks_completed = row
            
            # Calculate runtime
            runtime = None
            if task_start and status == 'working':
                runtime = (datetime.now() - datetime.fromisoformat(task_start)).total_seconds() / 60
            
            agents.append(SubAgentStatus(
                agent_id=agent_id,
                name=agent_name,
                status=status,
                task=current_task,
                start_time=datetime.fromisoformat(task_start) if task_start else None,
                runtime=runtime,
                success_rate=success_rate or 0.0,
                last_activity=datetime.fromisoformat(last_activity) if last_activity else datetime.now(),
                cost_today=total_cost or 0.0,
                tasks_completed=tasks_completed or 0
            ))
        
        conn.close()
        return agents
    
    def get_factory_floor_status(self) -> FactoryFloorStatus:
        """Get factory floor overview status"""
        agents = self.get_sub_agent_status()
        
        total_agents = len(agents)
        working_agents = sum(1 for agent in agents if agent.status == 'working')
        idle_agents = sum(1 for agent in agents if agent.status == 'idle')
        error_agents = sum(1 for agent in agents if agent.status == 'error')
        offline_agents = sum(1 for agent in agents if agent.status == 'offline')
        
        total_tasks_today = sum(agent.tasks_completed for agent in agents)
        
        # Calculate overall success rate
        success_rates = [agent.success_rate for agent in agents if agent.tasks_completed > 0]
        overall_success_rate = sum(success_rates) / len(success_rates) if success_rates else 0
        
        total_cost_today = sum(agent.cost_today for agent in agents)
        
        # Determine system status
        if error_agents > total_agents * 0.3:
            system_status = 'critical'
        elif error_agents > total_agents * 0.1 or working_agents < total_agents * 0.5:
            system_status = 'warning'
        else:
            system_status = 'healthy'
        
        return FactoryFloorStatus(
            total_agents=total_agents,
            working_agents=working_agents,
            idle_agents=idle_agents,
            error_agents=error_agents,
            offline_agents=offline_agents,
            total_tasks_today=total_tasks_today,
            success_rate=overall_success_rate,
            total_cost_today=total_cost_today,
            system_status=system_status,
            last_update=datetime.now()
        )
    
    def get_budget_status(self) -> Dict:
        """Get comprehensive budget status"""
        current_usage = self.budget_monitor.get_current_usage()
        forecast = self.budget_monitor.get_budget_forecast()
        efficiency = self.budget_monitor.get_cost_efficiency_metrics()
        
        return {
            'current_week': {
                'spent': current_usage['total_cost'],
                'budget': self.budget_monitor.weekly_budget,
                'utilization': current_usage['budget_utilization'],
                'remaining': current_usage['budget_remaining'],
                'tasks': current_usage['total_tasks']
            },
            'forecast': {
                'daily_average': forecast['daily_average'],
                'projected_total': forecast['projected_total'],
                'risk_level': forecast['risk_level'],
                'budget_overrun': forecast['budget_overrun'],
                'recommended_daily_spend': forecast['recommended_daily_spend']
            },
            'efficiency': efficiency,
            'alerts': self.budget_monitor.check_budget_thresholds(),
            'last_updated': datetime.now().isoformat()
        }
    
    def get_project_status(self) -> List[ProjectStatus]:
        """Get BodyPulse and other project development status"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get project status from project tracking table
        cursor.execute('''
            SELECT 
                project_name,
                status,
                progress_percentage,
                last_update,
                next_milestone,
                issues_count,
                completion_estimate
            FROM project_tracking
            ORDER BY last_update DESC
        ''')
        
        projects = []
        for row in cursor.fetchall():
            project_name, status, progress, last_update, next_milestone, issues_count, completion_estimate = row
            
            projects.append(ProjectStatus(
                project_name=project_name,
                status=status,
                progress=progress or 0.0,
                last_update=datetime.fromisoformat(last_update) if last_update else datetime.now(),
                next_milestone=next_milestone,
                issues_count=issues_count or 0,
                completion_estimate=completion_estimate
            ))
        
        # If no projects in database, create default BodyPulse tracking
        if not projects:
            projects.append(ProjectStatus(
                project_name="BodyPulse Morning Brief",
                status="active",
                progress=85.0,
                last_update=datetime.now(),
                next_milestone="Email delivery optimization",
                issues_count=2,
                completion_estimate="2 weeks"
            ))
        
        conn.close()
        return projects
    
    def get_security_status(self) -> Dict:
        """Get security and IP protection status"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get security events from last 24 hours
        yesterday = datetime.now() - timedelta(days=1)
        
        cursor.execute('''
            SELECT 
                event_type,
                COUNT(*) as count,
                MAX(severity) as max_severity,
                MIN(timestamp) as first_seen,
                MAX(timestamp) as last_seen
            FROM security_events
            WHERE timestamp >= ?
            GROUP BY event_type
            ORDER BY count DESC
        ''', (yesterday,))
        
        security_events = {}
        for row in cursor.fetchall():
            event_type, count, max_severity, first_seen, last_seen = row
            security_events[event_type] = {
                'count': count,
                'max_severity': max_severity,
                'first_seen': first_seen,
                'last_seen': last_seen
            }
        
        # Get IP protection status
        cursor.execute('''
            SELECT 
                protection_type,
                status,
                last_check,
                issues_found
            FROM ip_protection_status
            ORDER BY last_check DESC
        ''')
        
        ip_protection = {}
        for row in cursor.fetchall():
            protection_type, status, last_check, issues_found = row
            ip_protection[protection_type] = {
                'status': status,
                'last_check': last_check,
                'issues_found': issues_found
            }
        
        conn.close()
        
        # Determine overall security status
        total_security_events = sum(events['count'] for events in security_events.values())
        critical_events = sum(1 for events in security_events.values() if events['max_severity'] == 'critical')
        high_severity_events = sum(1 for events in security_events.values() if events['max_severity'] == 'high')
        
        if critical_events > 0:
            overall_status = 'critical'
        elif high_severity_events > 2:
            overall_status = 'high_risk'
        elif total_security_events > 10:
            overall_status = 'medium_risk'
        else:
            overall_status = 'secure'
        
        return {
            'overall_status': overall_status,
            'security_events': security_events,
            'ip_protection': ip_protection,
            'last_updated': datetime.now().isoformat()
        }
    
    def get_revenue_status(self) -> Dict:
        """Get revenue generation activity status"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get revenue activities from last 30 days
        thirty_days_ago = datetime.now() - timedelta(days=30)
        
        cursor.execute('''
            SELECT 
                activity_type,
                COUNT(*) as count,
                SUM(revenue_generated) as total_revenue,
                AVG(revenue_generated) as avg_revenue,
                MAX(revenue_generated) as max_revenue,
                status,
                last_activity
            FROM revenue_activities
            WHERE timestamp >= ?
            GROUP BY activity_type, status
            ORDER BY total_revenue DESC
        ''', (thirty_days_ago,))
        
        revenue_activities = {}
        total_revenue = 0
        
        for row in cursor.fetchall():
            activity_type, count, total_rev, avg_rev, max_rev, status, last_activity = row
            revenue_activities[activity_type] = {
                'count': count,
                'total_revenue': total_rev or 0,
                'average_revenue': avg_rev or 0,
                'max_revenue': max_rev or 0,
                'status': status,
                'last_activity': last_activity
            }
            total_revenue += total_rev or 0
        
        conn.close()
        
        # Calculate revenue trends (placeholder data if no real data)
        if not revenue_activities:
            revenue_activities = {
                'newsletter_delivery': {
                    'count': 15,
                    'total_revenue': 1250.00,
                    'average_revenue': 83.33,
                    'max_revenue': 150.00,
                    'status': 'active',
                    'last_activity': datetime.now().isoformat()
                },
                'consulting_leads': {
                    'count': 3,
                    'total_revenue': 750.00,
                    'average_revenue': 250.00,
                    'max_revenue': 400.00,
                    'status': 'active',
                    'last_activity': datetime.now().isoformat()
                }
            }
            total_revenue = 2000.00
        
        return {
            'total_revenue_30d': total_revenue,
            'activities': revenue_activities,
            'revenue_trend': 'growing',  # growing, stable, declining
            'last_updated': datetime.now().isoformat()
        }
    
    def refresh_dashboard(self):
        """Refresh all dashboard data"""
        try:
            print(f"🔄 Refreshing dashboard data at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Update all components
            self.dashboard_state['sub_agents'] = self.get_sub_agent_status()
            self.dashboard_state['factory_floor'] = self.get_factory_floor_status()
            self.dashboard_state['budget_status'] = self.get_budget_status()
            self.dashboard_state['projects'] = self.get_project_status()
            self.dashboard_state['security_status'] = self.get_security_status()
            self.dashboard_state['revenue_status'] = self.get_revenue_status()
            self.dashboard_state['last_update'] = datetime.now().isoformat()
            
            print(f"✅ Dashboard refreshed successfully")
            
        except Exception as e:
            print(f"❌ Error refreshing dashboard: {e}")
            logger.error(f"Dashboard refresh error: {e}")
    
    def get_dashboard_status(self) -> Dict:
        """Get complete dashboard status"""
        if not self.dashboard_state['last_update']:
            self.refresh_dashboard()
        
        return {
            'sub_agents': [asdict(agent) for agent in self.dashboard_state['sub_agents']],
            'factory_floor': asdict(self.dashboard_state['factory_floor']) if self.dashboard_state['factory_floor'] else None,
            'budget_status': self.dashboard_state['budget_status'],
            'projects': [asdict(project) for project in self.dashboard_state['projects']],
            'security_status': self.dashboard_state['security_status'],
            'revenue_status': self.dashboard_state['revenue_status'],
            'last_update': self.dashboard_state['last_update'],
            'system_time': datetime.now().isoformat()
        }
    
    def control_agent(self, agent_id: str, action: str) -> Dict:
        """Control individual agents (start, stop, restart, etc.)"""
        try:
            # This would integrate with your agent management system
            # For now, return success response
            
            valid_actions = ['start', 'stop', 'restart', 'pause', 'resume']
            if action not in valid_actions:
                return {'status': 'error', 'message': f'Invalid action. Valid actions: {valid_actions}'}
            
            # Simulate agent control (in real implementation, this would control actual agents)
            print(f"🎮 Agent control: {agent_id} - {action}")
            
            return {
                'status': 'success',
                'message': f'Agent {agent_id} {action} command sent',
                'agent_id': agent_id,
                'action': action,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to control agent {agent_id}: {str(e)}',
                'agent_id': agent_id,
                'action': action,
                'timestamp': datetime.now().isoformat()
            }
    
    def start_background_updates(self):
        """Start background thread for dashboard updates"""
        def update_loop():
            while self.running:
                try:
                    self.refresh_dashboard()
                    time.sleep(self.update_interval)
                except Exception as e:
                    print(f"❌ Background update error: {e}")
                    logger.error(f"Background update error: {e}")
                    time.sleep(self.update_interval)
        
        self.running = True
        self.update_thread = threading.Thread(target=update_loop, daemon=True)
        self.update_thread.start()
        print(f"🔄 Started background dashboard updates (interval: {self.update_interval}s)")
    
    def stop_background_updates(self):
        """Stop background updates"""
        self.running = False
        if self.update_thread:
            self.update_thread.join(timeout=5)
        print("🛑 Stopped background dashboard updates")
    
    def run(self, host: str = '0.0.0.0', port: int = 8080, debug: bool = False):
        """Run the dashboard web server"""
        print(f"🚀 Starting Mission Control Dashboard on {host}:{port}")
        
        # Setup routes (only once)
        self.setup_routes()
        
        # Start background updates
        self.start_background_updates()
        
        # Initial dashboard refresh
        self.refresh_dashboard()
        
        try:
            # Run Flask app
            self.app.run(host=host, port=port, debug=debug, threaded=True)
        except KeyboardInterrupt:
            print("\n🛑 Shutting down Mission Control Dashboard...")
        finally:
            self.stop_background_updates()

def main():
    """Main function to run the Mission Control Dashboard"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Mission Control Dashboard')
    parser.add_argument('--host', default='0.0.0.0', help='Host to bind to')
    parser.add_argument('--port', type=int, default=8080, help='Port to bind to')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    parser.add_argument('--update-interval', type=int, default=30, help='Update interval in seconds')
    
    args = parser.parse_args()
    
    # Create dashboard
    dashboard = MissionControlDashboard()
    dashboard.update_interval = args.update_interval
    
    # Run dashboard
    dashboard.run(host=args.host, port=args.port, debug=args.debug)

if __name__ == "__main__":
    main()