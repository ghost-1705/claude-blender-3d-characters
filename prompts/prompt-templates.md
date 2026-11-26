# Reusable Single-Prompt Character Templates

Swap the `[BRACKETED]` fields to generate any character style in a single prompt.

---

## Template 1: Procedural `bpy` Character (Free & Local)

```text
Clear the Blender scene and build a stylized 3D character from scratch using bpy: [CHARACTER CONCEPT, e.g., "a cute steampunk owl mechanic wearing brass goggles and a leather apron"].

Specifications:
- Orientation & Scale: Face -Y, feet/base flush on Z = 0, total height [HEIGHT, e.g., 1.5m].
- Organization: Collection "[NAME]_Character", parented to Root Empty "[NAME]_Root".
- Anatomy & Props:
  - Head: [HEAD DETAILS, e.g., "rounded head, large glowing amber goggle lenses, small beak, ear tufts"]
  - Body: [BODY DETAILS, e.g., "plump torso, leather apron with pocket, brass gear badge"]
  - Limbs: [LIMB DETAILS, e.g., "articulated wing-arms holding a tiny wrench, sturdy clawed feet"]
- Modifiers: Use Subdivision Surface (levels=2) and Bevel modifiers + smooth shading.
- PBR Materials (Blender 4.x safe): [LIST 3-5 MATERIALS WITH COLORS & ROUGHNESS].
- Rig: Create a simple Armature "[NAME]_Rig" with Root, Spine, Head, Arm.L/R, Leg.L/R bones.
- Stage & Check: Add a curved backdrop, 3-point area lighting, and a 3/4 camera. Switch to Material Preview, capture a viewport screenshot, and fix any clipping or floating parts.
```

---

## Template 2: AI Mesh + `bpy` Staging & Export (Rodin / Hunyuan3D)

```text
Generate and stage a 3D character in Blender using MCP:
1. Call the 3D AI generator (Hyper3D Rodin or Hunyuan3D) with prompt:
   "[DETAILED CHARACTER DESCRIPTION, e.g., 'Stylized cyberpunk street courier with neon visor, techwear jacket, and hover boots, A-pose, PBR textures']"
2. Via bpy, place the imported model in collection "[NAME]_Character", orient it facing -Y, center X/Y at 0, snap its lowest point to Z = 0, and scale it to [HEIGHT, e.g., 1.8m].
3. Add 3-point studio lighting, a subtle ground pedestal, and a 3/4 camera.
4. Capture a viewport screenshot in Material Preview mode and verify textures, scale, and orientation.
5. (Optional) Export the staged character as a clean GLB to "[OUTPUT PATH, e.g., //exports/character.glb]".
```
