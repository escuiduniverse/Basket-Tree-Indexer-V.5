import html
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote


def encode_rel_href(rel_path: Path) -> str:
    return "/" + "/".join(quote(part) for part in rel_path.parts)


def render_tree(dir_path: Path, root_path: Path, is_root: bool = False) -> str:
    try:
        entries = list(os.scandir(dir_path))
    except PermissionError:
        return f"<li>{html.escape(dir_path.name)} <span class='ext'>NO ACCESS</span></li>"

    dirs = sorted(
        [e for e in entries if e.is_dir(follow_symlinks=False) and not e.name.startswith(".")],
        key=lambda e: e.name.lower(),
    )
    files = sorted(
        [e for e in entries if e.is_file(follow_symlinks=False) and e.name != "serve_tree.py"],
        key=lambda e: e.name.lower(),
    )

    ul_class = ' class="tree"' if is_root else ""
    open_attr = " open" if is_root else ""
    label = html.escape(dir_path.name or str(dir_path))

    parts = [f"<ul{ul_class}><li><details{open_attr}><summary>{label}</summary><ul>"]

    for d in dirs:
        parts.append(render_tree(Path(d.path), root_path=root_path, is_root=False))

    for f in files:
        file_path = Path(f.path)
        rel_href = html.escape(encode_rel_href(file_path.relative_to(root_path)))
        ext = file_path.suffix.lstrip(".").upper() or "FILE"
        parts.append(
            f"<li><a class='file-link' href='{rel_href}' target='_blank'>{html.escape(f.name)}</a>"
            f"<span class='ext'>{html.escape(ext)}</span></li>"
        )

    parts.append("</ul></details></li></ul>")
    return "".join(parts)


def build_index_html(root_path: Path) -> bytes:
    tree_html = render_tree(root_path, root_path=root_path, is_root=True)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>My File Server</title>
  <style>
    body {{ font-family: Arial, sans-serif; padding: 32px; font-size: 15px; color: #222; }}
    ul.tree, ul.tree ul {{ list-style: none; margin: 0; padding: 0; }}
    ul.tree ul {{ margin-left: 10px; padding-left: 24px; border-left: 2px solid #666; }}
    ul.tree li {{ position: relative; padding: 5px 0; }}
    ul.tree ul li::before {{
      content: ""; position: absolute; top: 16px; left: -24px;
      width: 19px; height: 2px; background-color: #666;
    }}
    ul.tree ul li:last-child::after {{
      content: ""; position: absolute; top: 18px; left: -26px;
      bottom: 0; width: 4px; background-color: #fff;
    }}
    summary {{
      cursor: pointer; list-style: none; display: inline-flex;
      align-items: center; font-weight: bold; user-select: none;
    }}
    summary::-webkit-details-marker {{ display: none; }}
    summary::before {{
      content: "+"; display: inline-flex; justify-content: center; align-items: center;
      width: 18px; height: 18px; margin-right: 8px; border: 1px solid #555;
      background-color: #f4f4f4; font-family: monospace; font-size: 14px;
    }}
    details[open] > summary::before {{ content: "-"; }}
    ul.tree ul li:has(> details)::before {{ width: 10px; }}
    a.file-link {{ color: #0b57d0; text-decoration: none; }}
    a.file-link:hover {{ text-decoration: underline; }}
    .ext {{
      font-size: 11px; color: #666; background: #f0f0f0;
      padding: 1px 6px; border-radius: 3px; margin-left: 6px;
    }}
  </style>
</head>
<body>
{tree_html}
</body>
</html>"""
    return page.encode("utf-8")


class TreeHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, root_dir: Path, **kwargs):
        self.root_dir = root_dir
        super().__init__(*args, directory=str(root_dir), **kwargs)

    def do_GET(self):
        clean_path = unquote(self.path.split("?", 1)[0])
        if clean_path in ("", "/"):
            content = build_index_html(self.root_dir)
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return
        return super().do_GET()


def main():
    target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8080

    handler = lambda *args, **kwargs: TreeHandler(*args, root_dir=target, **kwargs)
    server = ThreadingHTTPServer(("0.0.0.0", port), handler)
    print(f"Serving '{target}' on port {port} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()