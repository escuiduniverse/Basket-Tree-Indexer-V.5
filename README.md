# Basket Indexer — v5 (Live HTTP File Server)
> **📱 Android Version — Planned**
> An Android release of Basket Indexer is currently in the planning stage so you can browse and manage your indexed files directly on mobile. Development will take some time, so this repository remains focused on the Windows/Python server for now. Updates will be posted here once progress begins—stay tuned!

Version 5 of the Basket Indexer series (`escuiduniverse/basket-indexer-5`), upgrading the static HTML generator into a live, threaded Python HTTP file server with Windows startup automation.

## What's New vs. v4
- **Live HTTP Server:** Uses `ThreadingHTTPServer` and `SimpleHTTPRequestHandler` bound to `0.0.0.0` (default port `8080`) so files are served dynamically on every request—no static `index.html` written to disk.
  
- **Root-relative links & new tabs:** File links start with `/` and open in a new tab (`target="_blank"`), while hidden dot-folders (e.g., `.git`) and `serve_tree.py` itself are excluded from the tree.
  
- **Auto-restart wrapper (`start_tree.bat`):** Loops with a 5-second delay if the server process exits.
  
- **Run on boot (`Task Scheduler`):** Includes step-by-step instructions to launch at Windows startup and verify port `8080` via PowerShell.

## How to Use

### Run Manually
```bash
python serve_tree.py "C:\path\to\share" 8080
```
If no arguments are passed, it serves the current working directory on port `8080`. Open `http://localhost:8080` in your browser (or your PC's local IP on port 8080 from another device on the same network).

## Run Continuously on Windows Startup

**1.** Edit the paths in start_tree.bat to match where serve_tree.py lives and the folder you want to share.

**2.** Press Win + R, run taskschd.msc, and click Create Task... (e.g., ServeTree).

**3.** Under General, check Run whether user is logged in or not if you want it active before sign-in.

**4.** Under Triggers, add At startup.

**5.** Under Actions, set Start a program to start_tree.bat (and optionally set Start in to your shared folder).

**6.** Under Settings, uncheck Stop the task if it runs longer than... so it stays running.

### Check If It's Running (PowerShell)
  ```bash
    netstat -ano | findstr :8080
  ```
### How Version 5 Works

* **Dynamic Tree Server (`TreeHandler`, `build_index_html`, `main`):** Subclasses `SimpleHTTPRequestHandler` and intercepts `GET /` (ignoring query strings) to generate the HTML tree on the fly using `os.scandir`, while letting all other paths serve the actual files from `root_dir` via `super().do_GET()`.
  
* **Tree Filtering (`render_tree`):** Skips hidden directories starting with `.` and excludes `serve_tree.py` from file listings, encodes root-relative links (`encode_rel_href`), handles `PermissionError` with `NO ACCESS`, and opens file links in a new tab.
  
* **Keep-Alive Script (`start_tree.bat`):** Changes into the script directory, runs `python serve_tree.py "C:\path\to\folder" 8080`, waits 5 seconds (`timeout /t 5 /nobreak >nul`), and loops back to `:loop` so it restarts automatically if interrupted.

## Remote Access with Tailscale (Browse Anywhere)

Because `serve_tree.py` listens on `0.0.0.0` (default port `8080`), you can access your file tree securely from any of your devices over a private **Tailscale** network—no router port forwarding required.

### 1. Install and connect Tailscale
1. Install **Tailscale** on the Windows PC running `serve_tree.py` and sign in.
2. Install **Tailscale** on your phone, laptop, or other client device and sign in to the same Tailscale account.

### 2. Find your PC's Tailscale address
On the Windows host PC, check your Tailscale IP (it starts with `100.x.y.z`) or MagicDNS machine name:
- Open the Tailscale app and copy your device's **100.x.y.z** IP (or hostname).
- Or run in PowerShell:
  ```powershell
  tailscale ip -4
  ```
### 3. Allow port 8080 through Windows Firewall (if needed)
If your other devices time out when loading the page, allow inbound TCP traffic on port 8080 (ideally scoped to Tailscale's interface or Private profile):

**1.** Open Windows Defender Firewall with Advanced Security.

**2.** Click Inbound Rules > New Rule....

**3.** Choose Port > TCP, enter 8080, and select Allow the connection.

**4.** Apply it to Private (and Domain if used), then name it something like Basket Indexer v5 (8080).

### 4. Open your file server remotely
Make sure serve_tree.py (or your start_tree.bat Task Scheduler task) is running, then open your browser on any connected Tailscale device and go to:

```poweshell
  http://<YOUR-TAILSCALE-IP>:8080
```
  (Or http://<YOUR-PC-NAME>:8080 if MagicDNS is enabled.)

### Quick Troubleshooting
- **Verify the server is listening:** Run `netstat -ano | findstr :8080` in PowerShell on the host PC to confirm Python is active on port `8080`.

- **Keep it private:** Only your Tailscale devices can reach this `100.x.y.z` address—do not forward port `8080` to the public internet on your router.
