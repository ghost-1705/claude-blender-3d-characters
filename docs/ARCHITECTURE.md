# Architecture: How Claude Talks to Blender

Understanding what happens under the hood makes debugging and advanced single-prompt character workflows much easier.

---

## 1. The Three-Layer Pipeline

| Layer | Component | Responsibility | Transport |
|---|---|---|---|
| **1. AI Client** | Claude Desktop / Claude Code | Interprets your prompt, plans geometry/materials/rigging, invokes MCP tools | User UI / CLI |
| **2. MCP Bridge** | `uvx mcp-for-blender` | Exposes Blender capabilities as standard MCP tools to Claude | `stdio` (JSON-RPC) |
| **3. Blender Addon** | `addon.py` inside Blender | Runs a non-blocking TCP server on Blender's main timer thread; executes `bpy` safely | TCP Socket (`127.0.0.1:9876`) |

---

## 2. Why `bpy` Must Run on Blender's Main Thread

Blender's Python API (`bpy`) is **not thread-safe**. If a background socket thread tries to create meshes (`bpy.ops.mesh.primitive_uv_sphere_add`) or modify materials directly, Blender will crash with a segmentation fault.

To prevent this, `addon.py` uses a two-part pattern:
1. A **background socket thread** accepts JSON commands from the MCP server (`127.0.0.1:9876`).
2. A **main-thread timer callback** (`bpy.app.timers.register(...)`) dequeues the command on Blender's UI/event loop, executes the Python snippet or scene query, captures `stdout`/errors, and sends the JSON response back over the socket.

---

## 3. Typical MCP Tools Exposed to Claude

Depending on your enabled integrations in Blender's `N`-panel, Claude gains access to tools such as:

- **Scene Inspection:** `get_scene_info`, `get_object_info`, `get_viewport_screenshot`
- **Code Execution:** `execute_blender_code` (runs arbitrary `bpy` scripts for modeling, shaders, modifiers, armatures, lighting, rendering)
- **Asset & 3D AI Integrations (optional):**
  - **Poly Haven:** HDRIs, PBR textures, and environment models
  - **Sketchfab:** Search and import existing 3D assets
  - **Hyper3D Rodin / Tencent Hunyuan3D:** Generate textured 3D meshes from text or reference images

---

## 4. The Single-Prompt Visual Feedback Loop

When you give Claude a single prompt to build a 3D character, an effective Claude session automatically loops like this:

```text
[1] get_scene_info()
       │
       ▼
[2] execute_blender_code()  ──► Builds character mesh, PBR materials, rig, lights, camera
       │
       ▼
[3] get_viewport_screenshot()
       │
       ▼
[4] Claude visually inspects the PNG:
       ├─► Looks great? ──► Done! Reports summary to user.
       └─► Clipping / floating limb / dark lighting?
              └──► execute_blender_code() to fix offsets & lighting ──► Done!
```

That **build + screenshot + self-correct** loop is why a single well-crafted prompt can reliably produce clean, cohesive 3D characters.
