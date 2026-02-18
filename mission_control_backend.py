#!/usr/bin/env python3
"""
Professional Mission Control Backend Server
Real-time data feeds and API endpoints for the control room dashboard
"""

import asyncio
import json
import random
import time
from datetime import datetime
from typing import Dict, List, Any
import websockets
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import threading

class MissionControlData:
    """Centralized data management for mission control systems"""
    
    def __init__(self):
        self.metrics = {
            "active_agents": 12,
            "task_completion": 94,
            "response_time": 1.2,
            "system_load": 68,
            "budget_used": 3.75,
            "budget_remaining": 1.25,
            "api_calls": 47,
            "api_limit": 60,
            "uptime": "24h 37m",
            "version": "2.0.1"
        }
        
        self.model_routing = {
            "gpt4_turbo": {"usage": 45, "efficiency": 92, "cost_per_request": 0.03},
            "claude3": {"usage": 32, "efficiency": 88, "cost_per_request": 0.025},
            "gemini_pro": {"usage": 23, "efficiency": 85, "cost_per_request": 0.02}
        }
        
        self.agents = [
            {"id": "alpha", "name": "Agent Alpha", "status": "active", "task": "Email processing", "load": 85, "efficiency": 94},
            {"id": "beta", "name": "Agent Beta", "status": "active", "task": "Data analysis", "load": 72, "efficiency": 88},
            {"id": "gamma", "name": "Agent Gamma", "status": "idle", "task": "Standby", "load": 15, "efficiency": 100},
            {"id": "delta", "name": "Agent Delta", "status": "active", "task": "Web scraping", "load": 91, "efficiency": 91},
            {"id": "echo", "name": "Agent Echo", "status": "active", "task": "API monitoring", "load": 68, "efficiency": 87},
            {"id": "foxtrot", "name": "Agent Foxtrot", "status": "maintenance", "task": "Updating", "load": 45, "efficiency": 0}
        ]
        
        self.bodypulse_data = {
            "heart_rate": 72,
            "stress_level": 35,
            "activity_score": 78,
            "focus_duration": 45,
            "break_frequency": 3
        }
        
        self.performance_history = []
        self.activity_log = []
        self.system_alerts = []
        
        self.websocket_clients = set()
        self.running = True
        
        # Start background data generation
        self.start_data_generation()
    
    def start_data_generation(self):
        """Start background threads for data generation"""
        threading.Thread(target=self.generate_metrics_data, daemon=True).start()
        threading.Thread(target=self.generate_activity_log, daemon=True).start()
        threading.Thread(target=self.generate_performance_data, daemon=True).start()
        threading.Thread(target=self.generate_bodypulse_data, daemon=True).start()
    
    def generate_metrics_data(self):
        """Generate realistic metrics data"""
        while self.running:
            # Update core metrics
            self.metrics["active_agents"] = random.randint(10, 16)
            self.metrics["task_completion"] = random.randint(90, 98)
            self.metrics["response_time"] = round(random.uniform(0.8, 1.6), 1)
            self.metrics["system_load"] = random.randint(50, 85)
            
            # Update budget metrics
            self.metrics["api_calls"] = random.randint(45, 58)
            self.metrics["budget_used"] = round(random.uniform(3.5, 4.2), 2)
            self.metrics["budget_remaining"] = round(5.0 - self.metrics["budget_used"], 2)
            
            # Update model routing
            total = 100
            self.model_routing["gpt4_turbo"]["usage"] = random.randint(35, 55)
            self.model_routing["claude3"]["usage"] = random.randint(25, 40)
            self.model_routing["gemini_pro"]["usage"] = total - self.model_routing["gpt4_turbo"]["usage"] - self.model_routing["claude3"]["usage"]
            
            # Update agent status
            for agent in self.agents:
                if agent["status"] == "active":
                    agent["load"] = random.randint(60, 95)
                    agent["efficiency"] = random.randint(85, 98)
                elif agent["status"] == "idle":
                    agent["load"] = random.randint(5, 25)
                    agent["efficiency"] = 100
            
            time.sleep(5)  # Update every 5 seconds
    
    def generate_activity_log(self):
        """Generate system activity log"""
        activities = [
            "Agent processing task completed successfully",
            "Budget optimization algorithm updated",
            "API rate limit approaching threshold",
            "Model routing efficiency improved",
            "BodyPulse monitoring data synchronized",
            "System performance metrics updated",
            "Neural network training cycle completed",
            "Memory usage reaching 80% capacity",
            "Real-time chart data refreshed",
            "Agent deployment successful",
            "Email processing queue cleared",
            "Database optimization completed",
            "Security scan passed",
            "Backup system synchronized",
            "Cache cleared successfully"
        ]
        
        alert_types = ["info", "warning", "success", "error"]
        
        while self.running:
            activity = {
                "timestamp": datetime.now().isoformat(),
                "type": random.choice(alert_types),
                "message": random.choice(activities),
                "severity": random.randint(1, 5)
            }
            
            self.activity_log.append(activity)
            
            # Keep only last 50 activities
            if len(self.activity_log) > 50:
                self.activity_log.pop(0)
            
            # Generate occasional alerts
            if random.random() > 0.8:
                self.generate_alert(activity)
            
            time.sleep(3)  # New activity every 3 seconds
    
    def generate_performance_data(self):
        """Generate performance history data for charts"""
        while self.running:
            data_point = {
                "timestamp": datetime.now().isoformat(),
                "response_time": round(random.uniform(0.8, 1.6), 2),
                "throughput": random.randint(100, 500),
                "error_rate": round(random.uniform(0.1, 2.0), 2),
                "cpu_usage": random.randint(40, 80),
                "memory_usage": random.randint(60, 85)
            }
            
            self.performance_history.append(data_point)
            
            # Keep only last 100 data points
            if len(self.performance_history) > 100:
                self.performance_history.pop(0)
            
            time.sleep(2)  # New data point every 2 seconds
    
    def generate_bodypulse_data(self):
        """Generate BodyPulse biometric data"""
        while self.running:
            self.bodypulse_data = {
                "heart_rate": random.randint(65, 85),
                "stress_level": random.randint(20, 50),
                "activity_score": random.randint(70, 90),
                "focus_duration": random.randint(30, 60),
                "break_frequency": random.randint(2, 5)
            }
            
            time.sleep(10)  # Update every 10 seconds
    
    def generate_alert(self, activity):
        """Generate system alerts"""
        if activity["type"] == "warning" or activity["type"] == "error":
            alert = {
                "id": f"alert_{int(time.time())}",
                "timestamp": activity["timestamp"],
                "type": activity["type"],
                "message": activity["message"],
                "acknowledged": False,
                "priority": activity["severity"]
            }
            
            self.system_alerts.append(alert)
            
            # Keep only last 10 alerts
            if len(self.system_alerts) > 10:
                self.system_alerts.pop(0)
    
    async def broadcast_update(self, update_type: str, data: Dict[str, Any]):
        """Broadcast updates to all connected WebSocket clients"""
        if self.websocket_clients:
            message = json.dumps({
                "type": update_type,
                "timestamp": datetime.now().isoformat(),
                "data": data
            })
            
            # Send to all connected clients
            disconnected_clients = set()
            for client in self.websocket_clients:
                try:
                    await client.send_text(message)
                except:
                    disconnected_clients.add(client)
            
            # Remove disconnected clients
            self.websocket_clients -= disconnected_clients

# Initialize global data manager
mission_data = MissionControlData()

# FastAPI app initialization
app = FastAPI(
    title="Professional Mission Control API",
    description="Real-time data feeds for mission control dashboard",
    version="2.0.1"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for API requests/responses
class MetricsResponse(BaseModel):
    active_agents: int
    task_completion: int
    response_time: float
    system_load: int
    budget_used: float
    budget_remaining: float
    api_calls: int
    api_limit: int

class ModelRoutingResponse(BaseModel):
    gpt4_turbo: Dict[str, Any]
    claude3: Dict[str, Any]
    gemini_pro: Dict[str, Any]

class AgentResponse(BaseModel):
    agents: List[Dict[str, Any]]

class ActivityResponse(BaseModel):
    activities: List[Dict[str, Any]]

class BodyPulseResponse(BaseModel):
    heart_rate: int
    stress_level: int
    activity_score: int
    focus_duration: int
    break_frequency: int

# API Endpoints
@app.get("/")
async def root():
    return {"message": "Professional Mission Control API", "version": "2.0.1", "status": "operational"}

@app.get("/metrics", response_model=MetricsResponse)
async def get_metrics():
    return mission_data.metrics

@app.get("/model-routing", response_model=ModelRoutingResponse)
async def get_model_routing():
    return mission_data.model_routing

@app.get("/agents", response_model=AgentResponse)
async def get_agents():
    return {"agents": mission_data.agents}

@app.get("/activities", response_model=ActivityResponse)
async def get_activities():
    return {"activities": mission_data.activity_log}

@app.get("/bodypulse", response_model=BodyPulseResponse)
async def get_bodypulse():
    return mission_data.bodypulse_data

@app.get("/performance-history")
async def get_performance_history(limit: int = 50):
    return {"history": mission_data.performance_history[-limit:]}

@app.get("/alerts")
async def get_alerts():
    return {"alerts": mission_data.system_alerts}

@app.post("/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str):
    for alert in mission_data.system_alerts:
        if alert["id"] == alert_id:
            alert["acknowledged"] = True
            return {"message": "Alert acknowledged", "alert_id": alert_id}
    return {"message": "Alert not found", "alert_id": alert_id}

# WebSocket endpoint for real-time updates
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    mission_data.websocket_clients.add(websocket)
    
    try:
        # Send initial data
        await websocket.send_text(json.dumps({
            "type": "initial_data",
            "timestamp": datetime.now().isoformat(),
            "data": {
                "metrics": mission_data.metrics,
                "model_routing": mission_data.model_routing,
                "agents": mission_data.agents,
                "bodypulse": mission_data.bodypulse_data
            }
        }))
        
        # Keep connection alive and send periodic updates
        while True:
            # Send heartbeat
            await websocket.send_text(json.dumps({
                "type": "heartbeat",
                "timestamp": datetime.now().isoformat()
            }))
            
            await asyncio.sleep(30)  # Heartbeat every 30 seconds
            
    except WebSocketDisconnect:
        mission_data.websocket_clients.discard(websocket)
        print(f"WebSocket client disconnected")
    except Exception as e:
        print(f"WebSocket error: {e}")
        mission_data.websocket_clients.discard(websocket)

# Background task to broadcast updates
async def broadcast_updates():
    """Background task to broadcast real-time updates"""
    while True:
        try:
            # Broadcast metrics update
            await mission_data.broadcast_update("metrics", mission_data.metrics)
            
            # Broadcast model routing update
            await mission_data.broadcast_update("model_routing", mission_data.model_routing)
            
            # Broadcast agents update
            await mission_data.broadcast_update("agents", {"agents": mission_data.agents})
            
            # Broadcast BodyPulse update
            await mission_data.broadcast_update("bodypulse", mission_data.bodypulse_data)
            
            # Broadcast latest activity
            if mission_data.activity_log:
                await mission_data.broadcast_update("activity", mission_data.activity_log[-1])
            
        except Exception as e:
            print(f"Broadcast error: {e}")
        
        await asyncio.sleep(5)  # Broadcast every 5 seconds

# Startup event
@app.on_event("startup")
async def startup_event():
    # Start background broadcast task
    asyncio.create_task(broadcast_updates())
    print("🚀 Professional Mission Control Backend Started")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    mission_data.running = False
    print("🛑 Professional Mission Control Backend Stopped")

if __name__ == "__main__":
    uvicorn.run(
        "mission_control_backend:app",
        host="0.0.0.0",
        port=8765,
        reload=True,
        log_level="info"
    )