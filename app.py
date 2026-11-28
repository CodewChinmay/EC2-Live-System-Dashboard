import json, os, platform, shutil, socket, time
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 5000

def get_info():
    mem = {}
    for line in open("/proc/meminfo"):
        k, v = line.split(":")
        mem[k] = int(v.split()[0]) // 1024
    used = mem["MemTotal"] - mem["MemAvailable"]

    d = shutil.disk_usage("/")
    s = int(float(open("/proc/uptime").read().split()[0]))

    return {
        "Hostname": socket.gethostname(),
        "Private IP": socket.gethostbyname(socket.gethostname()),
        "OS": platform.platform(),
        "Kernel": platform.release(),
        "CPU Cores": os.cpu_count(),
        "Load Average": " ".join(open("/proc/loadavg").read().split()[:3]),
        "Memory": f"{used} MB / {mem['MemTotal']} MB",
        "Disk": f"{d.used // 10**9} GB / {d.total // 10**9} GB",
        "Uptime": f"{s // 86400}d {s % 86400 // 3600}h {s % 3600 // 60}m",
        "Python": platform.python_version(),
        "Time": time.strftime("%Y-%m-%d %H:%M:%S"),
    }

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/data"):
            body = json.dumps(get_info()).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)

    def log_message(self, *args):
        pass

HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
