import threading
from web_server import app
from scheduler import start_scheduler
import os

def run_web_server():
    """Run Flask web server in a separate thread"""
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)

def run_scheduler():
    """Run the forex signal bot scheduler"""
    start_scheduler()

if __name__ == '__main__':
    # Start web server in background thread
    web_thread = threading.Thread(target=run_web_server, daemon=True)
    web_thread.start()
    
    print("🌐 Web server started")
    
    # Run scheduler in main thread
    run_scheduler()