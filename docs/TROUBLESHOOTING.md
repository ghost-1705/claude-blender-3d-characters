# Troubleshooting Guide

Common connection, environment, and Blender Python issues—and how to fix them quickly.

---

## 1. `spawn uvx ENOENT` or `uvx: command not found` in Claude Desktop

**Cause:** GUI applications (Claude Desktop on macOS/Windows) don't always load shell PATH modifications from `.zshrc`, `.bashrc`, or PowerShell profiles.

**Fix:**
1. Find the full path to `uvx` in your terminal:
   - macOS/Linux: `which uvx` (typically `/Users/<you>/.local/bin/uvx` or `/opt/homebrew/bin/uvx`)
   - Windows: `where.exe uvx` (typically `C:\Users\<you>\.local\bin\uvx.exe`)
2. Put that exact absolute path in `claude_desktop_config.json`:
   ```json
   {
     "mcpServers": {
       "blender": {
         "command": "/Users/YOUR_USERNAME/.local/bin/uvx",
         "args": ["mcp-for-blender"]
       }
     }
   }
   ```
3. Fully quit and restart Claude Desktop.

---

## 2. `ConnectionRefusedError` / Cannot Connect to Blender on Port `9876`

**Cause:** Either Blender isn't open, or the MCP addon server hasn't been started in the current Blender session.

**Fix:**
1. Open Blender.
2. In the **3D Viewport**, press **`N`** to open the sidebar.
3. Open the **MCP / BlenderMCP** tab and click **Start MCP Server** / **Connect to MCP server**.
4. Test with:
   ```bash
   python3 scripts/verify_connection.py
   ```
5. Check that no firewall or VPN is blocking `127.0.0.1:9876`, and that only **one** Blender instance is running the server on port `9876`.

---

## 3. Blender Freezes or Crashes When Claude Runs a Script

**Cause:** Usually caused by an outdated version of `addon.py`, an infinite loop, or an extremely high Subdivision Surface level (e.g., level 6+ on dense geometry).

**Fix:**
- Update both `addon.py` (from `ahujasid/mcp-for-blender`) and `uvx`:
  ```bash
  uvx --refresh mcp-for-blender --help
  ```
- In your prompt, specify sensible Subdivision levels (`levels=2, render_levels=2`).

---

## 4. `KeyError: 'Specular'` or Material Node Errors in Blender 4.x

**Cause:** Blender 4.0+ updated several input socket names on the `Principled BSDF` shader node (`Specular` → `Specular IOR Level`, `Emission` → `Emission Color`, `Clearcoat` → `Coat Weight`).

**Fix:**
- Load [prompts/system-prompt-character-artist.md](../prompts/system-prompt-character-artist.md) as your Claude Project instruction, or add *"Target Blender 4.x Principled BSDF socket names safely"* to your prompt.

---

## 5. Character Appears Sideways, Upside-Down, or Floating

**Cause:** Imported AI meshes (`.glb` / `.obj`) sometimes use Y-up instead of Blender's Z-up, or have their origin at the center instead of their feet.

**Fix:**
- Ask Claude: *"Apply all transforms, align the bounding box bottom (`min_z`) to `Z = 0`, center X/Y at `0`, and face the character toward `-Y`."*
- Or use the normalization logic in [scripts/setup_character_stage.py](../scripts/setup_character_stage.py).
