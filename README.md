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
python serve_tree.py "C:\path\to\folder" 8080
```
If no arguments are passed, it serves the current working directory on port 8080. Open http://localhost:8080 in your browser (or your PC's local IP on port 8080 from another device on the same network).

## Run Continuously on Windows Startup

- **1.** Edit the paths in start_tree.bat to match where serve_tree.py lives and the folder you want to share.

- **2.** Press Win + R, run taskschd.msc, and click Create Task... (e.g., ServeTree).

- **3.** Under General, check Run whether user is logged in or not if you want it active before sign-in.

- **4.** Under Triggers, add At startup.

- **5.** Under Actions, set Start a program to start_tree.bat (and optionally set Start in to your shared folder).

- **6.** Under Settings, uncheck Stop the task if it runs longer than... so it stays running.

### Check If It's Running (PowerShell)
  ```bash
    netstat -ano | findstr :8080
  ```
### How Version 5 Works

* **Dynamic Tree Server (`TreeHandler`, `build_index_html`, `main`):** Subclasses `SimpleHTTPRequestHandler` and intercepts `GET /` (ignoring query strings) to generate the HTML tree on the fly using `os.scandir`, while letting all other paths serve the actual files from `root_dir` via `super().do_GET()`.
  
* **Tree Filtering (`render_tree`):** Skips hidden directories starting with `.` and excludes `serve_tree.py` from file listings, encodes root-relative links (`encode_rel_href`), handles `PermissionError` with `NO ACCESS`, and opens file links in a new tab.
  
* **Keep-Alive Script (`start_tree.bat`):** Changes into the script directory, runs `python serve_tree.py "G:\FILES" 8080`, waits 5 seconds (`timeout /t 5 /nobreak >nul`), and loops back to `:loop` so it restarts automatically if interrupted.
