from datetime import datetime, timezone
import os
import platform
import socket
import time

from flask import Flask, jsonify, render_template

app = Flask(__name__)
_STARTED_MONOTONIC = time.monotonic()
_STARTED_UTC = datetime.now(timezone.utc).isoformat()


def get_system_details():
    """Return basic host details using Python's standard library."""
    uptime_seconds = int(time.monotonic() - _STARTED_MONOTONIC)
    try:
        with open('/proc/uptime', encoding='utf-8') as f:
            uptime_seconds = int(float(f.read().split()[0]))
    except (OSError, ValueError, IndexError):
        pass

    disk = os.statvfs('/')
    total = disk.f_blocks * disk.f_frsize
    free = disk.f_bavail * disk.f_frsize

    return {
        'hostname': socket.gethostname(),
        'operating_system': platform.platform(),
        'python_version': platform.python_version(),
        'architecture': platform.machine(),
        'processor': platform.processor() or 'Not reported',
        'cpu_count': os.cpu_count(),
        'uptime_seconds': uptime_seconds,
        'root_disk_total_gb': round(total / (1024 ** 3), 2),
        'root_disk_used_gb': round((total - free) / (1024 ** 3), 2),
        'root_disk_free_gb': round(free / (1024 ** 3), 2),
        'application_started_at_utc': _STARTED_UTC,
    }


@app.get('/')
def index():
    return render_template('index.html', details=get_system_details())


@app.get('/health')
def health():
    return jsonify({'status': 'UP'}), 200


@app.get('/api/system')
def system_details():
    return jsonify(get_system_details()), 200


if __name__ == '__main__':
    # Flask's built-in server is intended for this learning lab only.
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', '5000')), debug=False)
