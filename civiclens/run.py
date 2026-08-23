#!/usr/bin/env python3
"""
CivicLens - AI-Powered Civic Problem Intelligence Platform
Main Startup Script
"""
import uvicorn

if __name__ == "__main__":
    print("\n=======================================================")
    print("  [CIVICLENS AI] - URBAN PROBLEM INTELLIGENCE PLATFORM")
    print("=======================================================")
    print("  * Starting FastAPI Web Server at http://127.0.0.1:8000")
    print("  * Live City Incident Map:        http://127.0.0.1:8000/map")
    print("  * Citizen Report Portal:         http://127.0.0.1:8000/report")
    print("  * Municipal Command Center:      http://127.0.0.1:8000/admin")
    print("  * Citizen Ticket Tracker:        http://127.0.0.1:8000/track")
    print("  * Interactive API Docs:          http://127.0.0.1:8000/docs")
    print("=======================================================\n")
    
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
