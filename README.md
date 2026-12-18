# Basket Indexer — v5 (Live HTTP File Server)

Version 5 of the Basket Indexer series (`escuiduniverse/basket-indexer-5`), upgrading the static HTML generator into a live, threaded Python HTTP file server with Windows startup automation.

## What's New vs. v4
- **Live HTTP Server:** Uses `ThreadingHTTPServer` and `SimpleHTTPRequestHandler` bound to `0.0.0.0` (default port `8080`) so files are served dynamically on every request—no static `index.html` written to disk.
  
- **Root-relative links & new tabs:** File links start with `/` and open in a new tab (`target="_blank"`), while hidden dot-folders (e.g., `.git`) and `serve_tree.py` itself are excluded from the tree.
  
- **Auto-restart wrapper (`start_tree.bat`):** Loops with a 5-second delay if the server process exits.
  
- **Run on boot (`Task Scheduler`):** Includes step-by-step instructions to launch at Windows startup and verify port `8080` via PowerShell.

## How to Use

### Run Manually
```bash
python serve_tree.py "G:\FILES" 8080
```
If no arguments are passed, it serves the current working directory on port 8080. Open http://localhost:8080 in your browser (or your PC's local IP on port 8080 from another device on the same network).

## Run Continuously on Windows Startup
