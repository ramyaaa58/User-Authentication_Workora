import http.server
import socketserver
import json
import base64

PORT = 8000

users = {}
tokens = {}

def generate_token(username):
    token = base64.b64encode(username.encode()).decode()
    tokens[token] = username
    return token

class Handler(http.server.SimpleHTTPRequestHandler):

    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(html_page.encode())

        elif self.path == '/protected':
            token = self.headers.get('Authorization')

            if token in tokens:
                self.send_response(200)
                self.end_headers()
                self.wfile.write(f"Welcome {tokens[token]}! Secure Dashboard Access".encode())
            else:
                self.send_response(403)
                self.end_headers()
                self.wfile.write(b"Invalid Token")

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        body = self.rfile.read(content_length)
        data = json.loads(body)

        if self.path == '/register':
            users[data['username']] = data['password']
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"User Registered")

        elif self.path == '/login':
            username = data['username']
            password = data['password']

            if username in users and users[username] == password:
                token = generate_token(username)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(token.encode())
            else:
                self.send_response(401)
                self.end_headers()
                self.wfile.write(b"Invalid Login")

html_page = """
<!DOCTYPE html>
<html>
<head>
<title>Auth Dashboard</title>

<style>
body {
    font-family: 'Segoe UI';
    background: linear-gradient(135deg, #667eea, #764ba2);
    margin: 0;
}

.container {
    width: 350px;
    margin: 80px auto;
    background: white;
    padding: 25px;
    border-radius: 15px;
    box-shadow: 0px 10px 30px rgba(0,0,0,0.2);
    text-align: center;
}

h1 {
    margin-bottom: 10px;
}

input {
    width: 90%;
    padding: 12px;
    margin: 10px;
    border-radius: 8px;
    border: 1px solid #ddd;
}

button {
    width: 95%;
    padding: 12px;
    margin: 10px;
    border: none;
    border-radius: 8px;
    background: #667eea;
    color: white;
    font-weight: bold;
    cursor: pointer;
}

button:hover {
    background: #5a67d8;
}

.token {
    font-size: 12px;
    word-wrap: break-word;
    color: green;
}

.badge {
    background: orange;
    padding: 5px 10px;
    border-radius: 20px;
    color: white;
    font-size: 12px;
}
</style>
</head>

<body>

<div class="container">
<h1>Auth System <span class="badge">Pending</span></h1>

<input id="ruser" placeholder="Username">
<input id="rpass" placeholder="Password">
<button onclick="register()">Register</button>

<input id="luser" placeholder="Username">
<input id="lpass" placeholder="Password">
<button onclick="login()">Login</button>

<button onclick="getData()">Access Dashboard</button>

<p class="token" id="output"></p>
</div>

<script>
let token = "";

async function register() {
    await fetch('/register', {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({
            username: document.getElementById('ruser').value,
            password: document.getElementById('rpass').value
        })
    });
    alert("Registered Successfully");
}

async function login() {
    let res = await fetch('/login', {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({
            username: document.getElementById('luser').value,
            password: document.getElementById('lpass').value
        })
    });
    token = await res.text();
    document.getElementById('output').innerText = "Token: " + token;
}

async function getData() {
    let res = await fetch('/protected', {
        headers:{'Authorization': token}
    });
    let data = await res.text();
    alert(data);
}
</script>

</body>
</html>
"""

with socketserver.TCPServer(("", PORT), Handler) as httpd:
    print("Server running at http://localhost:8000")
    httpd.serve_forever()