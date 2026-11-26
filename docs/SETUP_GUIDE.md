# Detailed Setup Guide (Windows, macOS & Linux)

This guide walks through every step required to connect **Claude** and **Blender** cleanly on your operating system.

---

## 1. Install Blender

Download and install **Blender 3.6 LTS** or **Blender 4.x** from [blender.org/download](https://www.blender.org/download/).

> Note: Blender 4.0+ uses updated `Principled BSDF` socket names (for example, `Specular IOR Level` instead of `Specular`, and `Coat Weight` instead of `Clearcoat`). Tell Claude your Blender version if you run an older 3.x release, or ask Claude to check `bpy.app.version` automatically.

---

## 2. Install `uv` (for `uvx`)

`mcp-for-blender` is distributed as a Python package run via `uvx`.

### macOS & Linux
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```
Restart your terminal and confirm `uvx` is available:
```bash
which uvx
uvx --version
```

### Windows (PowerShell)
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```
Restart PowerShell and confirm:
```powershell
where.exe uvx
uvx --version
```

---

## 3. Install the Blender MCP Addon

1. Download `addon.py` from the official `mcp-for-blender` repo:
   - [https://github.com/ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender)
2. Launch **Blender**.
3. Open **Edit → Preferences → Add-ons**.
4. Click **Install...** (in Blender 4.2+, click the top-right `⌄` dropdown → **Install from Disk...**).
5. Select `addon.py`.
6. Search for **MCP** in the add-ons list and enable the checkbox.
7. Close Preferences.
8. In the **3D Viewport**, press **`N`** to toggle the right-hand sidebar.
9. Click the **BlenderMCP** / **MCP** tab:
   - (Optional) Check **Hyper3D Rodin**, **Hunyuan3D**, or **Poly Haven** if you want external AI mesh/asset generation.
   - Click **Connect to MCP server** (or **Start MCP Server**).

---

## 4. Configure Claude

### Option A: Claude Desktop

Locate or create `claude_desktop_config.json`:

| OS | File Path |
|---|---|
| **macOS** | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| **Windows** | `%APPDATA%\Claude\claude_desktop_config.json` |
| **Linux** | `~/.config/Claude/claude_desktop_config.json` |

Paste the contents of [configs/claude_desktop_config.json](../configs/claude_desktop_config.json):

```json
{
  "mcpServers": {
    "blender": {
      "command": "uvx",
      "args": ["mcp-for-blender"]
    }
  }
}
```

> **Important for macOS/Windows GUI apps:** GUI apps often don't inherit shell `PATH` edits from `~/.zshrc` or PowerShell profiles. If Claude Desktop reports `spawn uvx ENOENT`, replace `"command": "uvx"` with the full path printed by `which uvx` or `where.exe uvx` (see [configs/claude_desktop_config.windows.json](../configs/claude_desktop_config.windows.json)).

Restart Claude Desktop **completely** (Quit from menu bar / system tray, then reopen).

### Option B: Claude Code (CLI)

Run:
```bash
bash configs/claude_code_setup.sh
```
Or manually:
```bash
claude mcp add blender -- uvx mcp-for-blender
claude mcp list
```

---

## 5. Smoke Test

1. Ensure Blender is open and the MCP server toggle in the `N`-panel is **running**.
2. Run the connection check script in this repo:
   ```bash
   python3 scripts/verify_connection.py
   ```
3. In Claude, send:
   > *"List the objects in my Blender scene, then add a smooth red torus floating 1 meter above the origin."*
4. Approve the tool call when prompted. If the torus appears in Blender, you're ready to generate full 3D characters!
