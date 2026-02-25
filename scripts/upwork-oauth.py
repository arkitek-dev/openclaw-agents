#!/usr/bin/env python3
"""
Upwork OAuth 2.0 Flow Handler
Generates authorization URL and exchanges code for access token
"""

import json
import http.server
import socketserver
import urllib.parse
from pathlib import Path

# Load credentials
creds_path = Path(__file__).parent.parent / ".upwork-credentials.json"
with open(creds_path) as f:
    creds = json.load(f)

API_KEY = creds["api_key"]
API_SECRET = creds["api_secret"]
CALLBACK_URL = creds["callback_url"]
PORT = 8080

# Upwork OAuth endpoints
AUTH_URL = "https://www.upwork.com/ab/account-security/oauth2/authorize"
TOKEN_URL = "https://www.upwork.com/api/v3/oauth2/token"

class OAuthHandler(http.server.SimpleHTTPRequestHandler):
    """Handle OAuth callback"""
    
    def do_GET(self):
        # Parse query parameters
        query = urllib.parse.urlparse(self.path).query
        params = urllib.parse.parse_qs(query)
        
        if 'code' in params:
            auth_code = params['code'][0]
            
            # Send success response to browser
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b"""
                <html><body>
                <h1>Authorization Successful!</h1>
                <p>You can close this window and return to the terminal.</p>
                </body></html>
            """)
            
            # Save the authorization code
            with open(creds_path, 'r+') as f:
                data = json.load(f)
                data['auth_code'] = auth_code
                f.seek(0)
                json.dump(data, f, indent=2)
                f.truncate()
            
            print(f"\n✅ Authorization code received: {auth_code}")
            print("Shutting down server...")
            
            # Shut down server
            import threading
            threading.Thread(target=self.server.shutdown).start()
        else:
            self.send_error(400, "No authorization code received")
    
    def log_message(self, format, *args):
        # Suppress log messages
        pass


def main():
    # Generate authorization URL
    auth_params = {
        'response_type': 'code',
        'client_id': API_KEY,
        'redirect_uri': CALLBACK_URL
    }
    
    auth_url_full = f"{AUTH_URL}?{urllib.parse.urlencode(auth_params)}"
    
    print("=" * 60)
    print("Upwork OAuth 2.0 Authorization")
    print("=" * 60)
    print("\n1. Starting local server on port 8080...")
    print("2. Open this URL in your browser:\n")
    print(auth_url_full)
    print("\n3. Authorize the app")
    print("4. You'll be redirected back here automatically\n")
    print("=" * 60)
    
    # Start local server
    with socketserver.TCPServer(("", PORT), OAuthHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n❌ Authorization cancelled")


if __name__ == "__main__":
    main()
