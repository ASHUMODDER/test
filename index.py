from http.server import BaseHTTPRequestHandler
import json
import urllib.request
import urllib.parse
import ssl
from urllib.parse import urlparse, parse_qs

class handler(BaseHTTPRequestHandler):

    def do_GET(self):
        # CORS
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

        # Query parse
        parsed_path = urlparse(self.path)
        query_params = parse_qs(parsed_path.query)

        user_id = query_params.get('user_id', [None])[0]

        if not user_id:
            response = {
                "error": "User ID required",
                "usage": "/api?user_id=123456789"
            }
            self.wfile.write(json.dumps(response).encode())
            return

        # Verify player
        result = self.verify_player(user_id)

        self.wfile.write(json.dumps(result).encode())

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def verify_player(self, user_id):

        url = "https://nextlevelbgmizone.com/api/verify-player"

        payload = urllib.parse.urlencode({
            "section_id": "1",
            "player_id": str(user_id)
        }).encode()

        headers = {
            "User-Agent": "Mozilla/5.0",
            "Content-Type": "application/x-www-form-urlencoded"
        }

        try:
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE

            req = urllib.request.Request(
                url,
                data=payload,
                headers=headers,
                method='POST'
            )

            with urllib.request.urlopen(req, context=context, timeout=10) as response:

                response_data = response.read().decode('utf-8')

                try:
                    return json.loads(response_data)
                except:
                    return {
                        "raw_response": response_data
                    }

        except urllib.error.HTTPError as e:
            return {
                "error": f"HTTP Error {e.code}"
            }

        except Exception as e:
            return {
                "error": str(e)
            }