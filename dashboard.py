"""
Web dashboard for displaying job alerts
"""
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
from datetime import datetime
import config
from database import JobDatabase


app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
socketio = SocketIO(app, cors_allowed_origins="*")

db = JobDatabase()


@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')


@app.route('/api/jobs')
def get_jobs():
    """API endpoint to get recent jobs with category and job type filtering"""
    hours = request.args.get('hours', 24, type=int)
    portal = request.args.get('portal', None)
    category = request.args.get('category', None)
    job_type = request.args.get('job_type', None)
    
    if portal:
        jobs = db.get_jobs_by_portal(portal, hours, category=category, job_type=job_type)
    else:
        jobs = db.get_recent_jobs(hours, filter_promoted=True, category=category, job_type=job_type)
    
    return jsonify({
        'success': True,
        'count': len(jobs),
        'jobs': jobs
    })


@app.route('/api/referral/<job_id>')
def get_referral(job_id):
    """API endpoint to get tailored referral templates for a job"""
    try:
        import sqlite3
        from referral_generator import generate_referral_kit
        
        conn = sqlite3.connect(config.DATABASE_PATH, timeout=30.0)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,))
        job = cursor.fetchone()
        conn.close()
        
        if not job:
            return jsonify({'success': False, 'error': 'Job not found'}), 404
            
        kit = generate_referral_kit(dict(job))
        return jsonify({
            'success': True,
            'job': {
                'title': job['title'],
                'company': job['company'],
                'url': job['url']
            },
            'templates': kit
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/stats')
def get_stats():
    """API endpoint to get statistics"""
    stats = db.get_statistics()
    return jsonify({
        'success': True,
        'stats': stats
    })


@app.route('/api/portals')
def get_portals():
    """API endpoint to get enabled portals"""
    return jsonify({
        'success': True,
        'portals': config.ENABLED_PORTALS
    })


@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print('Client connected')
    emit('connection_response', {'status': 'connected'})


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print('Client disconnected')


def notify_new_jobs(jobs):
    """Notify connected clients of new jobs"""
    socketio.emit('new_jobs', {'jobs': jobs})


def run_dashboard():
    """Run the dashboard server"""
    try:
        import os
        port = int(os.environ.get('PORT', config.DASHBOARD_PORT))
        host = os.environ.get('HOST', '0.0.0.0')
        print(f"\n{'='*60}")
        print(f"Starting Job Alert Dashboard on port {port}")
        print(f"URL: http://{host}:{port}")
        print(f"{'='*60}\n")
        
        socketio.run(
            app,
            host=host,
            port=port,
            debug=False,  # Must be False when running in background thread
            use_reloader=False,  # Reloader doesn't work in threads
            allow_unsafe_werkzeug=True,
            log_output=False  # Reduce noise
        )
    except Exception as e:
        print(f"\n❌ Dashboard failed to start: {e}")
        print(f"Tip: Make sure port {config.DASHBOARD_PORT} is not already in use")
        print(f"Try: lsof -i :{config.DASHBOARD_PORT}\n")


if __name__ == '__main__':
    run_dashboard()
