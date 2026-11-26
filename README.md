<p align="center">
  <img src="assets/logos/claude-logo.svg" alt="Claude Logo" width="64" height="64" />
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="assets/logos/blender-logo.svg" alt="Blender Logo" width="64" height="64" />
</p>

<h1 align="center">Claude + Blender: Single-Prompt 3D Character Creation Guide</h1>

<p align="center">
  A complete, practical guide and starter repository for connecting <strong>Claude</strong> (Claude Desktop or Claude Code) to <strong>Blender</strong> via the <strong>Model Context Protocol (MCP)</strong>—and generating complete, studio-lit, textured, and rigged <strong>3D characters from a single prompt</strong>.
</p>

---

## Table of Contents

- [How It Works (Architecture)](#-how-it-works-architecture)
- [Prerequisites](#-prerequisites)
- [Quick Start: Connect Claude to Blender](#-quick-start-connect-claude-to-blender)
  - [Step 1: Install `uv` (Python Package Runner)](#step-1-install-uv-python-package-runner)
  - [Step 2: Install & Enable the Blender MCP Addon](#step-2-install--enable-the-blender-mcp-addon)
  - [Step 3: Connect Claude Desktop or Claude Code](#step-3-connect-claude-desktop-or-claude-code)
  - [Step 4: Verify the Connection](#step-4-verify-the-connection)
- [Creating 3D Characters with a Single Prompt](#-creating-3d-characters-with-a-single-prompt)
  - [Method A: 100% Local Procedural `bpy` (Free, No API Keys)](#method-a-100-local-procedural-bpy-free-no-api-keys)
  - [Method B: AI Mesh Generation + Blender Auto-Stage (Hyper3D Rodin / Hunyuan3D)](#method-b-ai-mesh-generation--blender-auto-stage-hyper3d-rodin--hunyuan3d)
- [Repository Structure](#-repository-structure)
- [Included Scripts & Utilities](#-included-scripts--utilities)
- [Troubleshooting](#-troubleshooting)
- [Credits & License](#-credits--license)

---

## 🔌 How It Works (Architecture)

Connecting Claude to Blender relies on the open-source **`mcp-for-blender`** (formerly `blender-mcp`) bridge built on Anthropic's **Model Context Protocol (MCP)**:

```
┌─────────────────────────┐       stdio / JSON-RPC       ┌─────────────────────────┐
│     Claude Client       │ ◄──────────────────────────► │   MCP Server (Python)   │
│ (Claude Desktop / Code) │                              │   `uvx mcp-for-blender` │
└─────────────────────────┘                              └────────────┬────────────┘
                                                                      │
                                                            TCP Socket (localhost:9876)
                                                                      │
                                                                      ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│                                   Blender 3D                                     │
│  ┌────────────────────────────────────┐    ┌──────────────────────────────────┐  │
│  │  Blender MCP Addon (`addon.py`)    │ ─► │  Blender Python API (`bpy`)      │  │
│  │  - Listens on port 9876            │    │  - Meshes, Modifiers, PBR Shaders│  │
│  │  - Captures scene state & viewport │    │  - Armatures, Rigging, Lighting  │  │
│  └────────────────────────────────────┘    └──────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────────────┘
```

1. **You** write a single natural-language prompt in Claude describing the 3D character you want.
2. **Claude** breaks down the character into geometry, materials, rigging, lighting, and camera framing, then calls MCP tools (`execute_blender_code`, `get_scene_info`, `get_viewport_screenshot`, or 3D generation tools).
3. **The MCP Server** (`uvx mcp-for-blender`) forwards those tool calls over a local TCP socket (`127.0.0.1:9876`) to Blender.
4. **The Blender Addon** executes `bpy` commands inside your live Blender session, updates the 3D viewport in real time, and returns screenshots/results so Claude can inspect and refine its own work.

> Deep dive: See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## 📋 Prerequisites

| Requirement | Recommended Version | Notes |
|---|---|---|
| **Blender** | 3.6 LTS, 4.0+, or 4.2+ | [blender.org/download](https://www.blender.org/download/) |
| **Claude Client** | Claude Desktop **or** Claude Code CLI | Supports MCP servers |
| **Python / `uv`** | `uv` (latest) | Provides `uvx` to run `mcp-for-blender` cleanly |
| **OS** | Windows 10/11, macOS, or Linux | All three supported |

---

## 🚀 Quick Start: Connect Claude to Blender

### Step 1: Install `uv` (Python Package Runner)

`uvx` launches the MCP server in an isolated environment automatically without polluting your system Python.

**macOS / Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Verify installation (restart your terminal first):
```bash
uvx --version
```

---

### Step 2: Install & Enable the Blender MCP Addon

1. Download `addon.py` from the official repository: [github.com/ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender).
2. Open **Blender**.
3. Go to **Edit → Preferences → Add-ons**.
4. Click **Install...** (top-right dropdown in Blender 4.2+: **Install from Disk...**) and select `addon.py`.
5. Search for **`MCP`** and check the box next to **Interface: MCP for Blender** (or **Blender MCP**) to enable it.
6. In the **3D Viewport**, press **`N`** to open the right-hand sidebar.
7. Click the **BlenderMCP** / **MCP** tab and press **Connect to MCP server** (or **Start MCP Server**).
   - Leave Blender open! It is now listening on `localhost:9876`.

---

### Step 3: Connect Claude Desktop or Claude Code

#### Option 1: Claude Desktop

Open your Claude Desktop configuration file:
- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
- **Linux (unofficial/community wrappers):** `~/.config/Claude/claude_desktop_config.json`

Add the `blender` MCP server (also available in [configs/claude_desktop_config.json](configs/claude_desktop_config.json)):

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

> **Windows tip:** If `uvx` is not found by Claude Desktop, use the full path to `uvx.exe` (find it via `where uvx` in PowerShell). See [configs/claude_desktop_config.windows.json](configs/claude_desktop_config.windows.json).

**Completely quit and reopen Claude Desktop** (check your system tray/menu bar to ensure it didn't just minimize).

#### Option 2: Claude Code (Terminal CLI)

Run [configs/claude_code_setup.sh](configs/claude_code_setup.sh) or execute:

```bash
claude mcp add blender -- uvx mcp-for-blender
```

Verify Claude Code sees the server:
```bash
claude mcp list
```

---

### Step 4: Verify the Connection

1. Make sure Blender's MCP server is running in the `N`-panel sidebar.
2. Optionally run the local socket health check from this repo:
   ```bash
   python3 scripts/verify_connection.py
   ```
3. In Claude, send a test prompt:
   > *"Inspect the current Blender scene, delete the default cube, and create a metallic cyan sphere at the origin."*
4. Claude will ask for permission to call the Blender MCP tool—approve it and watch Blender update live!

> Full OS-specific walkthrough: [docs/SETUP_GUIDE.md](docs/SETUP_GUIDE.md)

---

## 🎨 Creating 3D Characters with a Single Prompt

There are **two ways** to create a 3D character in Blender with a single prompt to Claude. Choose the one that fits your goals:

| Feature | Method A: Procedural `bpy` | Method B: AI Mesh + `bpy` Polish |
|---|---|---|
| **External API Keys** | None (100% free & local) | Requires Hyper3D Rodin or Hunyuan3D key/local server |
| **Visual Style** | Stylized, chibi, robots, low-poly, geometric | Organic, detailed sculpts, complex clothing/creatures |
| **Editability** | Clean parametric meshes, modifiers, rigs | Dense triangulated/retopologized mesh + auto-stage |
| **Speed** | ~10–30 seconds | ~1–3 minutes (cloud/GPU generation) |

---

### Method A: 100% Local Procedural `bpy` (Free, No API Keys)

Because Claude can write and execute arbitrary `bpy` (Blender Python) scripts, a **well-structured single prompt** causes Claude to build the entire character hierarchy, assign PBR Principled BSDF materials, apply Subdivision/Mirror modifiers, attach a simple Armature rig, set up 3-point studio lighting, and frame a render camera—all in one shot.

**Copy & paste this single prompt into Claude:**

```text
Clear the default scene in Blender, then build a complete stylized 3D character from scratch using bpy: a friendly retro-futuristic helper robot ("Atlas-Bot").

Requirements:
1. Anatomy & Hierarchy:
   - Organize everything under a collection named "AtlasBot_Character" and parent all body parts to a root Empty at (0, 0, 0).
   - Rounded pill torso with a glowing chest core screen, beveled visor head with two expressive glowing cyan eyes and twin antenna ears, articulated shoulder spheres, cylindrical upper/lower arms with claw hands, hip pelvis, and sturdy rounded boots resting exactly on Z = 0.
   - Use Subdivision Surface and Bevel modifiers so silhouettes are smooth and clean.
2. PBR Materials:
   - Matte ceramic off-white armor, brushed dark gunmetal joints, anodized orange shoulder accents, glossy dark visor glass, and emissive cyan eyes/chest core.
3. Basic Armature:
   - Create a simple rig ("AtlasBot_Rig") with Root, Spine, Head, LeftArm, RightArm, LeftLeg, and RightLeg bones posed in a natural friendly idle stance.
4. Studio Stage & Render Setup:
   - Add a curved studio backdrop plane, 3-point area lighting (warm key, cool fill, crisp rim), and a camera framed at 3/4 front view.
   - Switch viewport shading to Material Preview and take a viewport screenshot so you can verify the proportions and fix any clipping.
```

> Want to see the exact kind of clean Python code this workflow produces? Run or inspect [scripts/examples/stylized_bot_character.py](scripts/examples/stylized_bot_character.py) directly inside Blender's Scripting tab or via `blender --background --python scripts/examples/stylized_bot_character.py`.

More single-prompt examples:
- [prompts/single-prompt-procedural-robot.md](prompts/single-prompt-procedural-robot.md)
- [prompts/single-prompt-stylized-knight.md](prompts/single-prompt-stylized-knight.md)
- [prompts/prompt-templates.md](prompts/prompt-templates.md)

---

### Method B: AI Mesh Generation + Blender Auto-Stage (Hyper3D Rodin / Hunyuan3D)

If you want highly organic creatures, detailed fantasy armor, or realistic clothing from a single prompt, enable **Hyper3D Rodin** or **Tencent Hunyuan3D** inside the Blender MCP addon sidebar (`N`-panel → MCP tab).

**Copy & paste this single prompt into Claude:**

```text
Create a game-ready stylized 3D character in Blender from a single pipeline:

1. Use the configured 3D AI generator (Hyper3D Rodin or Hunyuan3D) via MCP to generate a 3D character with this prompt:
   "Stylized heroic forest ranger fox character wearing a hooded emerald cloak, leather satchel, and boots, T-pose/A-pose, clean topology, PBR textures, game-ready character asset."
2. Once imported into Blender, run a bpy cleanup & staging script:
   - Remove the default cube/light if present and rename the imported character mesh to "ForestRanger_Character".
   - Set origin to geometry, align the bounding box bottom strictly to Z = 0, center X/Y at (0, 0), and scale the character to exactly 1.85 meters tall.
   - Add a 3-point studio lighting setup, a neutral dark-gray studio floor, and a 3/4 portrait camera.
   - Switch the 3D viewport to Material Preview mode and capture a viewport screenshot to confirm textures and silhouette look clean.
```

> Learn how to engineer single-prompt character specs in [docs/SINGLE_PROMPT_WORKFLOW.md](docs/SINGLE_PROMPT_WORKFLOW.md).

---

## 📁 Repository Structure

```text
claude-blender-3d-characters/
├── README.md                                  # You are here
├── LICENSE                                    # MIT License
├── .gitignore                                 # Ignore rules for Python & Blender artifacts
├── assets/
│   └── logos/
│       ├── claude-logo.svg                    # Claude vector icon (#D97757)
│       ├── blender-logo.svg                   # Blender vector icon (#F5792A)
│       └── README.md                          # Brand & trademark attribution notes
├── configs/
│   ├── claude_desktop_config.json             # Standard MCP config (macOS / Linux)
│   ├── claude_desktop_config.windows.json     # Windows MCP config reference
│   └── claude_code_setup.sh                   # Automated Claude Code MCP registration
├── docs/
│   ├── ARCHITECTURE.md                        # Deep dive: Claude ↔ MCP ↔ Blender socket flow
│   ├── SETUP_GUIDE.md                         # Step-by-step Windows / macOS / Linux guide
│   ├── SINGLE_PROMPT_WORKFLOW.md              # Prompt engineering for 3D character creation
│   └── TROUBLESHOOTING.md                     # Fixing common port, uvx, and addon issues
├── prompts/
│   ├── system-prompt-character-artist.md      # Custom system prompt for Claude Projects
│   ├── single-prompt-procedural-robot.md      # Single prompt: Procedural sci-fi bot
│   ├── single-prompt-stylized-knight.md       # Single prompt: Chibi knight with gear
│   ├── single-prompt-ai-mesh-character.md     # Single prompt: AI Mesh + bpy auto-stage
│   └── prompt-templates.md                    # Reusable character prompt blueprints
└── scripts/
    ├── verify_connection.py                   # Tests Blender MCP socket on localhost:9876
    ├── setup_character_stage.py               # Reusable bpy studio lighting & Z=0 normalizer
    └── examples/
        └── stylized_bot_character.py          # Standalone bpy script building a full character
```

---

## 🛠 Included Scripts & Utilities

- **[scripts/verify_connection.py](scripts/verify_connection.py)**: Checks whether the Blender MCP addon is listening on `127.0.0.1:9876` and responds to a `get_scene_info` ping.
- **[scripts/setup_character_stage.py](scripts/setup_character_stage.py)**: Reusable `bpy` helper that normalizes any selected character to `Z = 0`, scales it to human/stylized height, and builds a 3-point studio lighting stage + camera.
- **[scripts/examples/stylized_bot_character.py](scripts/examples/stylized_bot_character.py)**: A complete, runnable `bpy` character generator script showing the exact structure Claude produces when generating a procedural character from a single prompt.

---

## 🩺 Troubleshooting

Quick fixes for the most common issues (full guide in [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)):

- **`spawn uvx ENOENT` in Claude Desktop:** `uvx` isn't on the GUI app's `PATH`. Use the absolute path to `uvx` (e.g., `/Users/<you>/.local/bin/uvx` on macOS or `C:\Users\<you>\.local\bin\uvx.exe` on Windows) in `claude_desktop_config.json`.
- **Connection refused on port `9876`:** Open Blender → Press `N` in 3D Viewport → **MCP** tab → click **Start / Connect MCP Server**.
- **Claude creates overlapping parts:** Ask Claude to *"take a viewport screenshot and fix any clipping or floating parts"*—the MCP vision loop lets Claude inspect its own 3D output!

---

## 🙏 Credits & License

- Built around the open-source **[ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender)** project and Anthropic's **[Model Context Protocol](https://modelcontextprotocol.io/)**.
- Brand marks in [assets/logos/](assets/logos/README.md) are used solely to represent compatibility with **Claude** (Anthropic) and **Blender** (Blender Foundation).
- Licensed under the [MIT License](LICENSE).
