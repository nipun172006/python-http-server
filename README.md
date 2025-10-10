# HELLO SIR , I am Nipun Patel Thumu . Roll no - 10207 . I wrote the starting basic coding on my own and later generated bit of it . Tried to go through all the code and understand most of it. 
# Multi-threaded HTTP Server (Socket Programming)

A from-scratch HTTP/1.1 server implemented in Python using sockets and a custom thread pool. Supports serving static HTML and binary files, JSON uploads, keep-alive connections, host validation, and basic security hardening.

## Build & Run

Requirements:
- Python 3.9+

Setup and run:
1. Create venv and install Pillow (for asset generation):
   - macOS zsh
     - python3 -m venv .venv
     - source .venv/bin/activate
     - pip install Pillow
2. Generate sample assets (PNG/JPEG, including a large file >1MB):
   - python tools/generate_assets.py
3. Start the server (default host: 127.0.0.1, port: 8080, threads: 10):
   - python server.py 8080 127.0.0.1 10
4. Open http://127.0.0.1:8080 in your browser.

## Routes
- GET / -> serves `resources/index.html`
- GET /<file> -> serves files under `resources/`
- POST /upload (application/json) -> saves JSON to `resources/uploads/upload_*.json`
  

## Binary handling
- Files opened in binary mode and streamed in 8KB chunks (tunable) via `send_file`.
- Proper `Content-Length` set; images and txt are served as `application/octet-stream` with `Content-Disposition: attachment` for download semantics.
  

## Thread pool architecture
- Custom `ThreadPool` with a bounded `queue.Queue(maxsize=100)`.
- Main thread accepts sockets and enqueues; worker threads call `handle_client`.
- If the queue is full, the server replies `503 Service Unavailable` and closes the socket.
- Logs include pool status and per-request details.

## Connection management
- HTTP/1.1 keep-alive by default; configurable timeout (30s) and per-connection request limit (100).
- Determines connection policy based on version and `Connection` header.

## Security measures
- Path traversal protection using canonicalization and disallowing `..`, `./`, absolute, and home paths.
- Host header validation: only `localhost`, `127.0.0.1` with the bound port are accepted; missing host -> 400, mismatch -> 403.
- Standard error handling with consistent response formatting (400/403/404/405/415/500/503).

## Test files included
- HTML: `index.html`, `about.html`, `contact.html` (3+)
- PNG: `logo.png`, `large.png` (2+; `large.png` > 1MB)
- JPEG: `photo.jpg`, `photo2.jpg` (2+)
- Text: `sample.txt`, `sample2.txt` (2+)
- Sample JSON: `sample_upload.json`, `sample_upload2.json` (2+)

## How to test quickly
- Basic: `curl -i http://127.0.0.1:8080/` and `http://127.0.0.1:8080/about.html`
- Binary integrity:
  - `curl -sS -D /tmp/h -o /tmp/large.bin http://127.0.0.1:8080/large.png` then compare `shasum -a 256 resources/large.png /tmp/large.bin`
- Uploads:
  - `curl -i -H 'Content-Type: application/json' --data-binary @resources/sample_upload.json http://127.0.0.1:8080/upload`
- Security:
  - `curl -i --path-as-is 'http://127.0.0.1:8080/../etc/passwd'`
  - `printf 'GET / HTTP/1.1\r\n\r\n' | nc 127.0.0.1 8080`

## Known limitations
- Minimal MIME type mapping (html/css/js handled; images force download via `application/octet-stream`).
- No directory listing; only direct file paths served.
- Not production-hardened; no TLS, no rate-limiting.

## Repo & submission
1. Initialize a new Git repo and push:
   - git init
   - git add .
   - git commit -m "Initial commit: multi-threaded HTTP server"
   - git branch -M main
   - git remote add origin <your_repo_url>
   - git push -u origin main
2. Share the GitHub repository link for submission.
# Multi-threaded HTTP Server (Socket Programming)

A from-scratch HTTP/1.1 server in Python using TCP sockets and a thread pool. It serves static HTML and binary files for GET requests, processes JSON for POST /upload, and implements security features like path traversal protection and Host header validation.

## Architecture

- Listener socket binds to HOST:PORT (default 127.0.0.1:8080) with backlog=50
- Accept loop enqueues client sockets into a bounded queue
- Thread pool (N workers, default 10) dequeues and processes clients
- Each worker handles multiple HTTP requests per connection (keep-alive)
- Requests are parsed up to 8192 bytes, headers/body separated via CRLF CRLF
- GET serves files from `resources/` with safe path resolution and Content-Type mapping
- POST /upload accepts JSON and writes files to `resources/uploads/`

## Security Measures

- Path traversal protection: blocks `..`, `./`, absolute paths; canonicalizes targets and enforces they remain under `resources/`
- Host header validation: only `localhost:PORT` or `127.0.0.1:PORT` allowed; 400 if missing, 403 if mismatched
- Error handling: returns 400/403/404/405/415/500 and 503 when queue is saturated

## Connection Management

- HTTP/1.1: keep-alive by default unless `Connection: close`
- HTTP/1.0: close by default unless `Connection: keep-alive`
- Keep-Alive header: `timeout=30, max=100`
- Idle timeout: 30s; closes after 100 requests per connection

## Run

```bash
python3 server.py [port] [host] [max_threads]
# examples
python3 server.py
python3 server.py 8000 0.0.0.0 20
```

Visit http://127.0.0.1:8080/ in your browser.

## Test quickly

```bash
# GET Home
curl -i http://127.0.0.1:8080/

# Download text file (octet-stream)
curl -i http://127.0.0.1:8080/sample.txt -o /tmp/sample.txt

# POST /upload with JSON
curl -i -X POST http://127.0.0.1:8080/upload \
  -H 'Content-Type: application/json' \
  -d '@resources/sample_upload.json'
```

## Generate image assets

Install Pillow and generate images (includes a >1MB PNG):

```bash
pip3 install Pillow
python3 tools/generate_assets.py
```

Files will be created under `resources/`: `logo.png`, `photo.jpg`, `large.png`.

## Sample files present

- HTML: `index.html`, `about.html`, `contact.html`
- CSS/JS: `styles.css`, `app.js`
- Text: `sample.txt`, `sample2.txt`
- JSON: `sample_upload.json`
- Upload directory: `uploads/` (server writes here)

## Publish to GitHub (optional)

```bash
git init
git add .
git commit -m "Initial multi-threaded HTTP server"
# create a repo on GitHub named CnFinalProject, then:
# git remote add origin https://github.com/<your-username>/CnFinalProject.git
# git branch -M main
# git push -u origin main
```

## Known Limitations

- Max request size is 8192 bytes; large POST bodies beyond this limit will be truncated
- No directory index listing (only direct file serving)
- Not production-grade: no TLS, no compression, no range requests, no caching headers

## License
MIT
