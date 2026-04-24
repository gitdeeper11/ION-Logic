#!/usr/bin/env python
"""Simple HTTP server for ION-Logic dashboard API."""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import random
import time


class IONLogicAPIHandler(BaseHTTPRequestHandler):
    """Handle API requests for dashboard."""
    
    def do_GET(self):
        if self.path == '/api/lfi':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            # Generate realistic LFI data
            lfi = 0.35 + random.random() * 0.3
            if lfi < 0.20:
                status = "EXCELLENT"
            elif lfi < 0.38:
                status = "GOOD"
            elif lfi < 0.58:
                status = "MODERATE"
            elif lfi < 0.78:
                status = "CRITICAL"
            else:
                status = "COLLAPSE"
            
            data = {
                "lfi": round(lfi, 4),
                "status": status,
                "recommendation": "Seasonal impedance review scheduled" if status in ["GOOD", "MODERATE"] else "Continue monitoring",
                "nifp": round(0.4 + random.random() * 0.4, 4),
                "dhct": round(0.3 + random.random() * 0.4, 4),
                "rkt": round(0.3 + random.random() * 0.5, 4),
                "msc": round(0.2 + random.random() * 0.4, 4),
                "icfd": round(0.5 + random.random() * 0.3, 4),
                "ntii": round(0.4 + random.random() * 0.2, 4),
                "days": random.randint(14, 90),
                "confidence": round(0.8 + random.random() * 0.15, 2),
                "flux": f"{random.uniform(1e-5, 1e-3):.2e}",
                "debye": f"{random.uniform(0.3, 2.0):.2f} nm",
                "exchange": f"{random.uniform(1e-4, 1e-2):.2e}"
            }
            self.wfile.write(json.dumps(data).encode())
            
        elif self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            with open('index.html', 'rb') as f:
                self.wfile.write(f.read())
                
        elif self.path == '/dashboard' or self.path == '/dashboard.html':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            with open('dashboard.html', 'rb') as f:
                self.wfile.write(f.read())
                
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'Not Found')
    
    def log_message(self, format, *args):
        print(f"[API] {format % args}")


def main():
    port = 8080
    server = HTTPServer(('0.0.0.0', port), IONLogicAPIHandler)
    print(f"🚀 ION-Logic API Server running on http://localhost:{port}")
    print(f"📊 Dashboard: http://localhost:{port}/dashboard")
    print(f"📄 Landing Page: http://localhost:{port}")
    print("Press Ctrl+C to stop")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n✅ Server stopped")


if __name__ == "__main__":
    main()
