# Single-Prompt 3D Character Workflow

Getting a polished 3D character from a **single prompt** isn't magic—it's about giving Claude a clear **5-part specification** so it doesn't have to guess proportions, orientation, materials, or lighting.

---

## The 5-Part Single-Prompt Formula

Include these five blocks in your single prompt:

1. **Character Concept & Style**
   - Specify silhouette, archetype, and aesthetic (e.g., *chibi knight*, *retro helper robot*, *low-poly cyberpunk courier*, *cartoon mascot*).
   - State Blender coordinate conventions: **Z-up**, facing **-Y** (front view), feet planted cleanly at **`Z = 0`**.
2. **Modular Anatomy & Hierarchy**
   - Ask for a dedicated Collection (e.g., `Character_Name`) and a root Empty so the character is easy to move/scale as one unit.
   - List key parts explicitly: Head (eyes, visor/hair/hat), Torso, Arms/Hands, Legs/Boots, Props.
   - Request **Mirror** and **Subdivision Surface** modifiers (or **Bevel** modifiers) for smooth, intentional forms.
3. **PBR Materials & Color Palette**
   - Name 3–5 distinct materials with roughness/metallic targets (e.g., matte ceramic, brushed steel, warm leather, emissive visor cyan).
4. **Rigging / Posing**
   - Ask for a basic **Armature** (`Root`, `Spine`, `Head`, `Arm.L/R`, `Leg.L/R`) or a subtle heroic/idle pose rather than a stiff rigid cylinder stack.
5. **Stage, Lighting & Self-Check**
   - Ask Claude to add 3-point studio lighting (Key, Fill, Rim), a curved cyclorama backdrop, a framed camera, switch to **Material Preview** (or render a preview), and **take a viewport screenshot to fix any floating or intersecting parts**.

---

## Choosing Between Procedural `bpy` vs. AI Mesh Generation

### When to Use Pure Procedural `bpy`
- Robots, mechs, stylized/chibi characters, Minecraft/voxel heroes, low-poly RPG NPCs, cute mascots.
- **Why:** 100% free, runs completely offline/locally, produces clean parametric geometry with editable modifiers and exact bone placement.

### When to Use AI Mesh Generation (Hyper3D Rodin / Hunyuan3D)
- Realistic humans, detailed fantasy creatures, sculpted cloth folds, organic monsters.
- **Why:** Diffusion/transformer 3D models excel at organic sculpting—and Claude still adds huge value in the same single prompt by automatically:
  1. Dispatching the generation prompt via MCP,
  2. Importing the `.glb`/`.fbx`,
  3. Fixing its scale (e.g., `1.8m` tall) and grounding it at `Z = 0`,
  4. Setting up studio lighting, camera, and turntable animation or `.glb` export.

---

## Pro Tips for Better Single-Prompt Results

- **Always mention `bpy.app.version` safety:** In Blender 4.0+, `Principled BSDF` renamed `Specular` → `Specular IOR Level` and removed `Subsurface Color`. Our [system prompt](../prompts/system-prompt-character-artist.md) already teaches Claude to handle this cleanly.
- **Always end with a screenshot check:** Adding *"Capture a viewport screenshot and fix any clipping, floating parts, or dark lighting"* turns a blind script into a self-correcting visual agent.
- **Keep reusable staging separate:** You can also tell Claude to import or mirror the pattern in [scripts/setup_character_stage.py](../scripts/setup_character_stage.py).
