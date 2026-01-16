"""
Simple static file server for the frontend.
Serves files from the frontend directory with proper MIME types.
"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
import os


class CORSRequestHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()


def run_server(port=3000):
    # Change to frontend directory
    os.chdir(os.path.join(os.path.dirname(__file__), "..", "frontend"))

    server_address = ("", port)
    httpd = HTTPServer(server_address, CORSRequestHandler)

    print(f"Frontend server running at http://localhost:{port}")
    print("Press Ctrl+C to stop")

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        httpd.shutdown()


if __name__ == "__main__":
    run_server()
