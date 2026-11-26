# Single Prompt: Stylized Retro Robot ("Atlas-Bot")

**Mode:** 100% Local Procedural `bpy` (no external AI mesh API key needed).

## Prompt to Copy & Paste into Claude

```text
Clear the default Blender scene and create a complete, stylized 3D character from scratch using bpy: a friendly retro-futuristic helper robot named "AtlasBot", facing -Y and standing cleanly on Z = 0 at ~1.6m tall.

Build the entire character in one clean pipeline:
1. Collection & Hierarchy:
   - Create a collection "AtlasBot_Character" and a root Empty "AtlasBot_Root" at (0, 0, 0).
2. Character Anatomy (smooth, beveled, non-clipping geometry):
   - Rounded capsule/pill torso with a recessed front chest bezel and a glowing cyan heart/core indicator.
   - Pelvic hip block + ball joints connecting sturdy upper/lower legs and rounded boots whose soles sit flush on Z = 0.
   - Rounded shoulder pauldrons, cylindrical upper/lower arms, elbow spheres, and simple 2-prong friendly pincer hands in a relaxed A-pose/idle stance.
   - Rounded CRT-style head with a recessed dark glossy visor, two expressive glowing cyan eyes (slightly angled for friendliness), and twin side ear-discs with small antennas.
   - Apply Subdivision Surface (levels=2) or Bevel modifiers and smooth shading where appropriate.
3. PBR Materials (Blender 4.x safe Principled BSDF):
   - Ceramic_White: warm off-white matte armor (roughness 0.35).
   - Gunmetal_Dark: dark metallic frame/joints (metallic 0.85, roughness 0.35).
   - Accent_Orange: vibrant anodized orange shoulder/antenna accents (metallic 0.3, roughness 0.28).
   - Visor_Glass: glossy dark glass (roughness 0.05).
   - Glow_Cyan: emissive cyan eyes and chest core (strength 6.0).
4. Simple Armature:
   - Add an Armature "AtlasBot_Rig" with Root, Spine, Head, Arm.L, Arm.R, Leg.L, Leg.R bones aligned to the character proportions.
5. Studio Stage & Self-Inspection:
   - Add a soft curved studio backdrop, 3-point area lighting (warm Key, cool Fill, crisp Rim), and a camera framed on the character at a 3/4 angle.
   - Set the viewport to Material Preview and take a viewport screenshot to verify there are no floating parts or clipping; adjust anything that looks off.
```

> Reference output script: [scripts/examples/stylized_bot_character.py](../scripts/examples/stylized_bot_character.py)
