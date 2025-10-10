# Multi-threaded HTTP Server (My Step-by-Step Build)

Hi sir, Im Nipun Thumu . Roll no - 10207 .  this is my own HTTP/1.1 server built from scratch using Python sockets and threads. Below there's explanation on how I built it, why I made certain choices, and how to run and test it.

I used AI to help with wording, comments, and some boilerplate code. I  tested, and finalized all the code myself.



I wanted a simple but correct HTTP server that:
- serves static files (HTML in browser, PNG/JPEG/TXT as downloads),
- accepts JSON uploads via POST /upload and saves them,
- handles multiple clients at the same time using multithreading.
- keeps connections alive (HTTP/1.1) with a timeout and a max-requests limit


I kept it minimal without any complex features.

## How I built it 

1) Project setup
- I created a resources/ folder (with index.html, about.html, contact.html, images, and text files) and a resources/uploads/ folder for JSON uploads.


2) Command-line args and startup defaults
- I parse three arguments: port (default 8080), host (default 127.0.0.1), and max threads (default 10).


3) TCP socket and listen queue
- I created a TCP socket, set SO_REUSEADDR, bind to host:port, and listen(backlog=50).
- If bind fails, I made it such that it prints a clear error and exit.

4) Thread pool and a bounded queue
- I spin up a fixed number of worker threads.
- The main thread will accept connections and enqueues them.
- If the queue is full, I immediately reply 503 Service Unavailable and close the socket so the server doesn’t crash 

5) Reading and parsing requests (up to 8192 bytes)
- I read incoming data up to 8192 bytes and split headers from the body using the CRLF  marker.
- I’m strict enough to reject malformed requests with 400.

6) Host header validation (security)
- I only accept Host values that match my server (localhost:PORT or 127.0.0.1:PORT).
- Missing Host → 400. Mismatch → 403. I log these clearly for understanding.

7) Safe path resolution (security)
- I map “/” to resources/index.html.
- I reject paths with “..”, “./”, absolute paths, etc.
- I canonicalize the final path and ensure it stays under resources/. Violations → 403.

8) GET handling (HTML render + binary download)
- .html → text/html; charset=utf-8 (render in the browser).
- .txt/.png/.jpg/.jpeg → application/octet-stream with Content-Disposition: attachment to force download.
- I set Content-Length and Date/Server headers properly.
- Unsupported extensions → 415.

9) POST /upload (JSON only)
- I accept only Content-Type: application/json.
- I parse/validate the JSON. Invalid → 400. Wrong type → 415.
- I save the raw body into resources/uploads/upload_YYYYMMDD_HHMMSS_xxxx.json.
- I return 201 with a small JSON body { status, message, filepath }.

10) Connection management (keep-alive)
- HTTP/1.1: keep-alive by default unless the request says Connection: close.
- HTTP/1.0: close by default unless Connection: keep-alive.
- I enforce Keep-Alive: timeout=30 and max=100 requests/connection.
- After the limit or on timeout, I close the connection gracefully.

11) Errors and logging
- I return the required errors: 400/403/404/405/415/500/503.
- I log startup, connections, requests, security checks, file sends, and when clients are queued or served.



## U can manually test these 

Basic functionality
```bash
# Home page (HTML)
curl -i http://127.0.0.1:8080/

# About page (HTML)
curl -i http://127.0.0.1:8080/about.html

# Download text file (will save as binary)
curl -i http://127.0.0.1:8080/sample.txt -o /tmp/sample.txt

# Download PNG/JPEG (forced download via attachment)
curl -OJ http://127.0.0.1:8080/logo.png
curl -OJ http://127.0.0.1:8080/photo.jpg

# Upload JSON
curl -i -X POST http://127.0.0.1:8080/upload \
  -H 'Content-Type: application/json' \
  -d '{"hello":"world"}'
```

Error and security checks
```bash
# Missing file -> 404
curl -i http://127.0.0.1:8080/nope.png

# Wrong method -> 405
curl -i -X PUT http://127.0.0.1:8080/index.html

# Wrong Content-Type -> 415
curl -i -X POST http://127.0.0.1:8080/upload -d 'not-json'

# Path traversal (use --path-as-is to avoid client normalization) -> 403
curl -i --path-as-is 'http://127.0.0.1:8080/../etc/passwd'

# Missing Host header (raw HTTP) -> 400
printf "GET / HTTP/1.1\r\n\r\n" | nc 127.0.0.1 8080
```

Concurrency sanity checks (macOS)
```bash
# 5 parallel downloads (expect all 200)
jot 5 | xargs -P 5 -I{} curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8080/sample.txt

# To see 503 under saturation, run server with few threads:
# python3 server.py 8080 127.0.0.1 2
jot 100 | xargs -P 50 -I{} curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8080/large.png | sort | uniq -c
```

## Files I included
- HTML: index.html, about.html, contact.html
- Images: logo.png, photo.jpg, photo2.jpg, large.png (>1MB for big transfer tests)
- Text: sample.txt, sample2.txt
- Sample JSON: sample_upload.json (you can add more)
- uploads/ directory where the server writes POST results




That’s it, sir. I built it step by step, kept it clean and minimal, and verified each requirement with tests.
