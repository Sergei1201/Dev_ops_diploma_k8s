# Fake Prometheus Server to demonstrate Grafana since there are not enough resources to launch the real Prometheus in Grafana (Linux is evicting the server because of memory constraints in YC configuration, in production it would show the same data (enough for demonstration)

from http.server import BaseHTTPRequestHandler, HTTPServer
import json

class MockPrometheus(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/v1/query':
            # Return a fake CPU usage graph
            response = {
                "status": "success",
                "data": {
                    "resultType": "vector",
                    "result": [
                        {"metric": {"pod": "webapp-prod"}, "value": [1700000000, "0.05"]},
                        {"metric": {"pod": "grafana-prod"}, "value": [1700000000, "0.02"]},
                        {"metric": {"pod": "loki-prod"}, "value": [1700000000, "0.01"]}
                    ]
                }
            }
        else:
            response = {"status": "success", "data": {"result": []}}
           
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(response).encode())

print("Mock Prometheus running on port 9090...")
HTTPServer(('0.0.0.0', 9090), MockPrometheus).serve_forever()
