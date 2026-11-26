---
name: blender-3d-character-creator
description: >-
  End-to-end agent skill for connecting to a live Blender session via MCP
  (mcp-for-blender on 127.0.0.1:9876) and generating, rigging, shading,
  staging, and visually verifying complete 3D characters from a single prompt.
  Supports both 100% local procedural bpy generation and AI mesh generation
  (Hyper3D Rodin / Tencent Hunyuan3D) with automated studio cleanup.
---

# Blender Single-Prompt 3D Character Creator Skill

Use this skill whenever the user asks to create, generate, stage, rig, or render a **3D character in Blender** using **Claude + MCP** (`ahujasid/mcp-for-blender`).

---

## 1. Pre-Flight Checks

Before creating geometry or calling generative tools:

1. **Inspect the live scene first** by calling `get_scene_info()`.
   - Confirm the Blender connection on `127.0.0.1:9876` is active.
   - Note the Blender version (`bpy.app.version`) and existing scene objects.
2. **If connection fails:**
   - Instruct the user to open Blender → press `N` in the 3D Viewport → open the **MCP / BlenderMCP** tab → click **Connect to MCP server**.
   - Optionally point them to `python3 scripts/verify_connection.py` and `docs/TROUBLESHOOTING.md`.

---

## 2. Choose the Generation Pipeline

| Condition | Pipeline to Use |
|---|---|
| User wants a free/local stylized, chibi, robot, mech, or low-poly character (or no 3D AI generator is enabled) | **Method A: Procedural `bpy`** |
| Hyper3D Rodin or Tencent Hunyuan3D is enabled and user wants organic/sculpted anatomy or complex cloth | **Method B: AI Mesh + `bpy` Staging** |

---

## 3. Non-Negotiable 3D Character Standards

Apply these conventions on every character build:

1. **Coordinate & Orientation Discipline:**
   - Use Blender's **Z-up** world axis.
   - Face characters forward toward **`-Y`** (Front Orthographic `Numpad 1`).
   - Center `X = 0.0`, `Y = 0.0`, and snap the lowest bounding-box vertex / boot sole strictly to **`Z = 0.0`**.
   - Use real-world scale (`1.60m–1.90m` for humanoid adults, `1.20m–1.45m` for chibi/robots).
2. **Clean Scene Hierarchy:**
   - Create a dedicated Collection named `<CharacterName>_Character`.
   - Parent all character meshes and armatures to a single Root Empty (`<CharacterName>_Root`) at `(0, 0, 0)`.
   - Name every mesh, material, and bone meaningfully (never leave `Cube.001` or `Material.002`).
3. **Blender 3.x & 4.x Compatibility:**
   - Always guard `Principled BSDF` socket names across Blender versions:
     ```python
     def set_bsdf_input(bsdf, names, value):
         for name in names:
             if name in bsdf.inputs:
                 bsdf.inputs[name].default_value = value
                 return
     ```
   - Use `("Emission Color", "Emission")`, `("Specular IOR Level", "Specular")`, and `("Coat Weight", "Clearcoat")`.
4. **Surface Polish:**
   - Enable smooth shading (`use_smooth = True`) paired with `Bevel` and/or `Subdivision Surface` (`levels=2, render_levels=2`) so silhouettes never look like raw faceted primitives.

---

## 4. Execution Workflow

### Method A: Procedural `bpy` Character Build (Single Script Pass)

1. Clear default objects (`Cube`, default `Light`, default `Camera`) if starting fresh.
2. Build modular anatomy in logical order:
   - Feet / Boots (planted at `Z = 0`) → Legs → Pelvis → Torso → Neck & Head (eyes, visor/hair/hat) → Shoulders, Arms, Hands → Props.
   - Follow the pattern in `scripts/examples/stylized_bot_character.py`.
3. Assign 3–5 cohesive PBR materials (primary body, secondary dark joints/trim, accent color, glossy visor/eyes, emissive highlight).
4. Add a starter **Armature** (`<CharacterName>_Rig`) with `Root`, `Spine`, `Head`, `Arm.L`, `Arm.R`, `Leg.L`, and `Leg.R` bones aligned to the character.
5. Build the **Studio Stage** (`Studio_Stage` collection):
   - Neutral dark floor/backdrop plane (`Z = 0`).
   - 3-point area lighting: warm **Key** light, cool **Fill** light, crisp **Rim** light.
   - `50mm` **Camera** with a `TRACK_TO` constraint aimed at chest/head height from a 3/4 front angle.

### Method B: AI Mesh Generation + `bpy` Auto-Stage

1. Invoke the enabled MCP 3D generator (**Hyper3D Rodin** or **Hunyuan3D**) with a detailed prompt specifying:
   - Subject, clothing/gear, **A-pose / T-pose**, clean silhouette, and PBR textures.
2. After the mesh imports into Blender, run a `bpy` normalization pass (matching `scripts/setup_character_stage.py`):
   - Move imported objects into `<CharacterName>_Character`.
   - Apply transforms, orient toward `-Y`, center `X/Y` at `0`, snap `min_z` to `Z = 0`, and uniformly scale to the target height.
   - Build the 3-point studio lighting stage and `50mm` portrait camera.

---

## 5. Mandatory Visual Self-Check Loop

Never stop immediately after the first `execute_blender_code()` call:

1. Switch 3D Viewport shading to **`MATERIAL`** (`Material Preview`).
2. Call `get_viewport_screenshot()`.
3. Inspect the screenshot critically for:
   - Floating or detached limbs/accessories
   - Intersecting/clipping geometry
   - Wrong facing direction or feet sunk below `Z = 0`
   - Overexposed or overly dark lighting
4. If any issue is visible, run a targeted `execute_blender_code()` polish pass and take one final verification screenshot.

---

## 6. Repository Reference Map

- Setup & troubleshooting: `docs/SETUP_GUIDE.md`, `docs/TROUBLESHOOTING.md`
- Prompt blueprints: `prompts/prompt-templates.md`, `prompts/system-prompt-character-artist.md`
- Reusable staging helper: `scripts/setup_character_stage.py`
- Reference procedural character: `scripts/examples/stylized_bot_character.py`
- Interactive prompt builder & 3D preview: `docs/index.html`
