#!/usr/bin/env python
"""Lightweight API server for ION-Logic EIS analysis."""

import sys
import os
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.eis import EISParser, ImprovedEISToLFIConverter


class IONLogicHandler(BaseHTTPRequestHandler):
    """HTTP handler for ION-Logic API."""
    
    def do_GET(self):
        parsed = urlparse(self.path)
        
        if parsed.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b'''
            <html>
            <head><title>ION-Logic API</title></head>
            <body>
            <h1>ION-Logic API Server</h1>
            <p>Endpoints:</p>
            <ul>
            <li><b>GET /health</b> - Check server status</li>
            <li><b>GET /analyze?file=path/to/file.csv</b> - Analyze EIS file</li>
            <li><b>GET /lfi?rs=10&rct=50&warburg=5</b> - Compute LFI from parameters</li>
            </ul>
            </body>
            </html>
            ''')
        elif parsed.path == '/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "healthy", "version": "1.0.0"}).encode())
        elif parsed.path.startswith('/lfi'):
            params = parse_qs(parsed.query)
            try:
                rs = float(params.get('rs', [10])[0])
                rct = float(params.get('rct', [50])[0])
                warburg = float(params.get('warburg', [5])[0])
                
                # Simple LFI estimation from parameters
                nifp = min(1.0, rct / (rs * 50))
                dhct = min(1.0, 1.0 / (1.0 + rs / 10))
                rkt_val = min(1.0, 50 / rct) if rct > 0 else 0.5
                msc = min(1.0, rct / (rs * 100))
                icfd = min(1.0, 1.0 / (1.0 + warburg / 20))
                ntii = min(1.0, 0.37 + warburg / 100)
                
                lfi = 0.26 * nifp + 0.22 * dhct + 0.20 * rkt_val + 0.16 * msc + 0.10 * icfd + 0.06 * ntii
                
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
                
                result = {
                    "lfi": round(lfi, 4),
                    "status": status,
                    "descriptors": {
                        "nifp": round(nifp, 4),
                        "dhct": round(dhct, 4),
                        "rkt": round(rkt_val, 4),
                        "msc": round(msc, 4),
                        "icfd": round(icfd, 4),
                        "ntii": round(ntii, 4),
                    }
                }
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(result).encode())
            except Exception as e:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_POST(self):
        parsed = urlparse(self.path)
        
        if parsed.path == '/analyze':
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data)
                filepath = data.get('filepath', '')
                
                if not os.path.exists(filepath):
                    self.send_response(404)
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": "File not found"}).encode())
                    return
                
                parser = EISParser()
                spectrum = parser.parse_csv(filepath)
                converter = ImprovedEISToLFIConverter()
                lfi_result, eis_params, physics = converter.convert(spectrum)
                
                response = {
                    "lfi": round(lfi_result.lfi, 4),
                    "status": lfi_result.status,
                    "days_to_failure": lfi_result.days_to_failure,
                    "recommendation": lfi_result.intervention_recommendation,
                    "eis_parameters": {
                        "rs": round(eis_params.solution_resistance, 2),
                        "rct": round(eis_params.charge_transfer_resistance, 2),
                        "warburg": round(eis_params.warburg_coefficient, 2),
                    },
                    "descriptors": {
                        "nifp": round(lfi_result.nifp, 4),
                        "dhct": round(lfi_result.dhct, 4),
                        "rkt": round(lfi_result.rkt, 4),
                        "msc": round(lfi_result.msc, 4),
                        "icfd": round(lfi_result.icfd, 4),
                        "ntii": round(lfi_result.ntii, 4),
                    }
                }
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(response).encode())
            except Exception as e:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        print(f"[API] {format % args}")


def main():
    port = 8080
    server = HTTPServer(('localhost', port), IONLogicHandler)
    print(f"🚀 ION-Logic API Server running on http://localhost:{port}")
    print(f"📊 Health check: http://localhost:{port}/health")
    print(f"🔬 Example: http://localhost:{port}/lfi?rs=10&rct=50&warburg=5")
    print("Press Ctrl+C to stop")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n✅ Server stopped")


if __name__ == "__main__":
    main()
