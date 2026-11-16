#!/usr/bin/env python3
"""
Test that dashboard starts immediately without waiting for scraping
"""
import threading
import time
from dashboard import run_dashboard
import config

print("\n" + "="*70)
print("  DASHBOARD-ONLY TEST")
print("  Testing immediate dashboard availability")
print("="*70 + "\n")

print("Starting dashboard server...")
dashboard_thread = threading.Thread(target=run_dashboard, daemon=True)
dashboard_thread.start()

print("Waiting 3 seconds for dashboard to initialize...")
time.sleep(3)

print("\n" + "="*70)
print("  ✅ DASHBOARD SHOULD BE LIVE NOW!")
print(f"  🌐 Open: http://localhost:{config.DASHBOARD_PORT}")
print("  (It will be empty until scraping adds jobs)")
print("="*70 + "\n")

print("Press Ctrl+C to stop...")
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\nStopping...")
