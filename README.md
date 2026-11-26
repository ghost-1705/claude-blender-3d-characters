<p align="center">
  <img src="assets/hero-banner.svg" alt="Claude × Blender: Single-Prompt 3D Character Creation via MCP" width="100%" />
</p>

<p align="center">
  <a href="https://www.blender.org/"><img src="https://img.shields.io/badge/Blender-3.6%20%7C%204.0%20%7C%204.2%2B-F5792A?style=for-the-badge&logo=blender&logoColor=white" alt="Blender Versions" /></a>
  <a href="https://claude.ai/"><img src="https://img.shields.io/badge/Claude-Desktop%20%26%20Code-D97757?style=for-the-badge&logo=claude&logoColor=white" alt="Claude Desktop and Code" /></a>
  <a href="https://modelcontextprotocol.io/"><img src="https://img.shields.io/badge/Protocol-MCP-22D3EE?style=for-the-badge" alt="Model Context Protocol" /></a>
  <a href="https://ghost-1705.github.io/claude-blender-3d-characters/"><img src="https://img.shields.io/badge/Interactive-3D%20Prompt%20Studio-10B981?style=for-the-badge" alt="Interactive 3D Prompt Studio" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-64748B?style=for-the-badge" alt="MIT License" /></a>
</p>

<p align="center">
  <strong>Turn a single natural-language prompt into a textured, rigged, studio-lit 3D character inside Blender.</strong><br />
  Connect <strong>Claude</strong> to <strong>Blender</strong> via the Model Context Protocol (MCP) in under 3 minutes—with zero boilerplate scripts to manage by hand.
</p>

<p align="center">
  <a href="#-interactive-3d-prompt-studio">Interactive Studio</a> •
  <a href="#-how-one-prompt-becomes-a-3d-character">How It Works</a> •
  <a href="#-3-minute-quick-start">Quick Start</a> •
  <a href="#-single-prompt-3d-character-workflows">Single-Prompt Workflows</a> •
  <a href="#-repository-structure">Repo Map</a>
</p>

---

## ✨ Interactive 3D Prompt Studio

This repository includes a **zero-dependency interactive 3D Character Studio** ([docs/index.html](docs/index.html)) featuring:
- **Live 3D Viewport Preview** — Drag to orbit 360° around **Atlas-Bot**, **Sir Pip (Chibi Knight)**, or **Steampunk Owl**; switch between **Material Preview**, **Wireframe**, and **X-Ray + Armature Rig** modes.
- **Custom Single-Prompt Builder** — Tweak character height, colors, pipeline mode, and rigging options to generate a ready-to-paste Claude prompt with one click.
- **MCP Pipeline Simulator** — Step through the live `get_scene_info()` → `execute_blender_code()` → `get_viewport_screenshot()` loop.

> [!TIP]
> **Try it live or locally:**
> - **GitHub Pages:** Enable **Settings → Pages → Deploy from `main` / `/docs`** to host it at `https://ghost-1705.github.io/claude-blender-3d-characters/`.
> - **Local Browser:** Run `python3 -m http.server -d docs 8080` and open `http://localhost:8080`.

---

## 🧠 How One Prompt Becomes a 3D Character

Using [`ahujasid/mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender), Claude doesn't just generate static Python code—it **controls your live Blender session** and **visually inspects** its own output:

```mermaid
flowchart LR
    U(["🧑 Your Single Prompt"]) --> C["🤖 Claude<br/>(Desktop or Code)"]
    C <-->|"stdio / JSON-RPC"| M["🔌 MCP Server<br/>uvx mcp-for-blender"]
    M <-->|"TCP 127.0.0.1:9876"| A["🧩 Blender Addon<br/>addon.py"]
    A -->|"Main-thread bpy"| B["🟠 Blender 3D<br/>Meshes · PBR · Rig · Lights"]
    B -->|"Viewport PNG"| A
```

### The Visual Self-Correction Loop

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Claude
    participant Blender as Blender (via MCP :9876)

    User->>Claude: "Build Atlas-Bot: PBR armor, rig, 3-point stage"
    Claude->>Blender: get_scene_info()
    Blender-->>Claude: Blender version + current objects
    Claude->>Blender: execute_blender_code(build mesh, shaders, armature, camera)
    Blender-->>Claude: Success (stdout + hierarchy)
    Claude->>Blender: get_viewport_screenshot()
    Blender-->>Claude: Material Preview PNG
    Note over Claude: Inspects silhouette, grounding (Z=0), and lighting
    Claude->>Blender: execute_blender_code(polish pass if needed)
    Claude-->>User: Ready! Character staged & verified in Blender
```

> Deep dive: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

---

## ⚡ 3-Minute Quick Start

| Requirement | Recommended | Why |
|---|---|---|
| **Blender** | `3.6 LTS`, `4.0+`, or `4.2+` | Runs the live 3D scene & `addon.py` |
| **Claude Client** | Claude Desktop **or** Claude Code CLI | Sends MCP tool calls |
| **`uv` / `uvx`** | Latest | Launches `mcp-for-blender` in one command |

### 1. Install `uv` & the Blender MCP Addon

<details>
<summary><strong>Step 1 — Install <code>uv</code> (macOS, Linux, or Windows)</strong></summary>

**macOS / Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Verify in a fresh terminal:
```bash
uvx --version
```

</details>

<details>
<summary><strong>Step 2 — Install &amp; Start the Blender MCP Addon</strong></summary>

1. Download `addon.py` from [`ahujasid/mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender).
2. Open **Blender → Edit → Preferences → Add-ons → Install...** (in Blender 4.2+, **Install from Disk...**) and select `addon.py`.
3. Enable **MCP for Blender**.
4. In the **3D Viewport**, press **`N`** → open the **BlenderMCP / MCP** tab → click **Connect to MCP server** (starts `127.0.0.1:9876`).

</details>

### 2. Connect Claude (Choose Desktop or CLI)

<details open>
<summary><strong>Option A — Claude Desktop (<code>claude_desktop_config.json</code>)</strong></summary>

Add this to your config ([configs/claude_desktop_config.json](configs/claude_desktop_config.json)) and **fully quit & reopen** Claude Desktop:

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

| OS | Config Location |
|---|---|
| **macOS** | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| **Windows** | `%APPDATA%\Claude\claude_desktop_config.json` (see [Windows note](configs/claude_desktop_config.windows.json)) |
| **Linux** | `~/.config/Claude/claude_desktop_config.json` |

</details>

<details>
<summary><strong>Option B — Claude Code CLI (One Command)</strong></summary>

```bash
claude mcp add blender -- uvx mcp-for-blender
claude mcp list
```

Or run the included setup helper: [configs/claude_code_setup.sh](configs/claude_code_setup.sh).

</details>

### 3. Verify the Bridge

Run the included health check while Blender's MCP server is active:

```bash
python3 scripts/verify_connection.py
```

Then ask Claude:
> *"Inspect the Blender scene, remove the default cube, and place a metallic cyan sphere at the origin."*

> Full OS-by-OS instructions: [docs/SETUP_GUIDE.md](docs/SETUP_GUIDE.md)

---

## 🎨 Single-Prompt 3D Character Workflows

Pick the pipeline that matches your character style:

| Capability | Method A: Procedural `bpy` | Method B: AI Mesh + `bpy` Polish |
|---|---|---|
| **Cost / API Keys** | **100% Free & Local** (no extra keys) | Requires Hyper3D Rodin or Hunyuan3D |
| **Best For** | Robots, chibi heroes, stylized mascots, low-poly NPCs | Organic creatures, sculpted cloth, realistic fantasy assets |
| **Output Structure** | Clean parametric meshes, modifiers, named bones | High-detail textured mesh + normalized `Z = 0` stage |
| **Generation Time** | ~10–30 seconds | ~1–3 minutes |

### Method A: 100% Local Procedural `bpy` (Copy & Paste)

<details open>
<summary><strong>Single Prompt — Build "Atlas-Bot" (Mesh + PBR + Armature + Studio Stage)</strong></summary>

```text
Clear the default scene in Blender, then build a complete stylized 3D character from scratch using bpy: a friendly retro-futuristic helper robot ("AtlasBot"), facing -Y and standing cleanly on Z = 0 at ~1.6m tall.

Requirements:
1. Anatomy & Hierarchy:
   - Organize everything under collection "AtlasBot_Character" parented to Root Empty "AtlasBot_Root" at (0, 0, 0).
   - Rounded pill torso with glowing chest core, beveled visor head with glowing cyan eyes and twin antennas, articulated shoulder spheres, cylindrical arms/hands, hip pelvis, and boots resting flush on Z = 0.
   - Apply Subdivision Surface (levels=2) and Bevel modifiers for clean silhouettes.
2. PBR Materials (Blender 4.x safe Principled BSDF):
   - Ceramic off-white armor, brushed dark gunmetal joints, anodized orange shoulder accents, glossy dark visor glass, and emissive cyan eyes/chest core.
3. Basic Armature:
   - Create "AtlasBot_Rig" with Root, Spine, Head, Arm.L, Arm.R, Leg.L, and Leg.R bones.
4. Studio Stage & Self-Check:
   - Add a studio backdrop, 3-point area lighting (warm Key, cool Fill, crisp Rim), and a 3/4 portrait camera.
   - Switch viewport shading to Material Preview, call get_viewport_screenshot(), and fix any clipping or floating parts.
```

Want to inspect or run the exact `bpy` code offline? Check [scripts/examples/stylized_bot_character.py](scripts/examples/stylized_bot_character.py).

</details>

### Method B: AI Mesh Generation + Auto-Stage (Hyper3D Rodin / Hunyuan3D)

<details>
<summary><strong>Single Prompt — Generate Organic Character + Auto-Ground &amp; Light</strong></summary>

Enable **Hyper3D Rodin** or **Tencent Hunyuan3D** in Blender's `N`-panel MCP tab, then paste:

```text
Create a game-ready stylized 3D character in Blender from a single pipeline:

1. Use Hyper3D Rodin (or Hunyuan3D) via MCP to generate:
   "A stylized heroic forest ranger fox character wearing an emerald hooded cloak, leather satchel, and boots, A-pose, clean topology, PBR textures, game-ready character asset."
2. Run a bpy normalization & studio staging pass:
   - Place the imported mesh in collection "ForestRanger_Character", orient facing -Y, center X/Y at (0, 0), snap lowest vertex to Z = 0, and scale uniformly to 1.85 meters tall.
   - Add 3-point studio lighting, a neutral dark floor, and a 3/4 portrait camera.
   - Switch to Material Preview, capture a viewport screenshot, and verify textures and proportions.
```

</details>

### More Prompts & Templates

- [skill.md](skill.md) — Drop-in AI Agent Skill file (`blender-3d-character-creator`) for Claude / Antigravity workflows
- [prompts/system-prompt-character-artist.md](prompts/system-prompt-character-artist.md) — Drop into **Claude Project Instructions** for consistent Blender 4.x character output
- [prompts/single-prompt-stylized-knight.md](prompts/single-prompt-stylized-knight.md) — Chibi Knight (`Sir Pip`) with helmet plume, sword, shield, and cape
- [prompts/single-prompt-procedural-robot.md](prompts/single-prompt-procedural-robot.md) — Retro helper robot (`AtlasBot`)
- [prompts/single-prompt-ai-mesh-character.md](prompts/single-prompt-ai-mesh-character.md) — AI mesh generation + `bpy` normalization
- [prompts/prompt-templates.md](prompts/prompt-templates.md) — Fill-in-the-blank blueprints for any character

---

## 📁 Repository Structure

```text
claude-blender-3d-characters/
├── README.md                                  # Visual guide, Mermaid diagrams & quick start
├── skill.md                                   # Reusable AI agent skill for Blender 3D characters
├── LICENSE                                    # MIT License
├── .gitignore                                 # Ignore rules for Python & Blender artifacts
├── assets/
│   ├── hero-banner.svg                        # Animated README hero banner
│   └── logos/
│       ├── claude-logo.svg                    # Claude vector icon (#D97757)
│       ├── blender-logo.svg                   # Blender vector icon (#F5792A)
│       └── README.md                          # Brand & trademark attribution notes
├── configs/
│   ├── claude_desktop_config.json             # Standard MCP config (macOS / Linux)
│   ├── claude_desktop_config.windows.json     # Windows MCP config reference
│   └── claude_code_setup.sh                   # Automated Claude Code MCP registration
├── docs/
│   ├── index.html                             # Interactive 3D Character Preview & Prompt Studio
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

## 🩺 Troubleshooting Cheat Sheet

<details>
<summary><strong>Quick Fixes for Common Issues</strong> (full guide in <code>docs/TROUBLESHOOTING.md</code>)</summary>

| Symptom | Fix |
|---|---|
| `spawn uvx ENOENT` in Claude Desktop | GUI apps often miss shell `PATH`. Use the full path (`which uvx` / `where.exe uvx`) inside `claude_desktop_config.json`. |
| `ConnectionRefusedError` on port `9876` | Open Blender → press `N` in 3D Viewport → **MCP** tab → click **Start / Connect MCP Server**. |
| `KeyError: 'Specular'` in Blender 4.x | Use [prompts/system-prompt-character-artist.md](prompts/system-prompt-character-artist.md) so `Principled BSDF` sockets are guarded across 3.x/4.x. |
| Overlapping or floating limbs | Tell Claude: *"Take a viewport screenshot and fix any clipping or floating parts."* |

</details>

---

## 🙏 Credits & License

- Built around the open-source **[`ahujasid/mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender)** bridge and Anthropic's **[Model Context Protocol](https://modelcontextprotocol.io/)**.
- Brand marks in [assets/logos/](assets/logos/README.md) are used solely to represent compatibility with **Claude** (Anthropic) and **Blender** (Blender Foundation).
- Licensed under the [MIT License](LICENSE).
