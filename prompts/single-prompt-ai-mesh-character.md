# Single Prompt: AI-Generated 3D Character + Blender Auto-Stage

**Mode:** Generative AI Mesh (**Hyper3D Rodin** or **Tencent Hunyuan3D** enabled in Blender MCP sidebar) + `bpy` Cleanup & Studio Staging.

## Prompt to Copy & Paste into Claude

```text
Using our Blender MCP connection, generate and stage a complete game-ready 3D character from a single pipeline:

1. AI 3D Generation:
   - Use the enabled 3D generator tool (Hyper3D Rodin or Hunyuan3D) to generate a character from this prompt:
     "A stylized fantasy forest ranger fox character wearing an emerald hooded cloak, leather utility belt, satchel, and sturdy boots, standing in an A-pose, clean silhouette, vibrant PBR textures, game-ready character."
2. Scene Cleanup & Normalization (via execute_blender_code):
   - Remove any default Cube/Light/Camera if still present.
   - Organize the imported character under a collection named "ForestRanger_Character" and rename the main mesh to "ForestRanger_Mesh".
   - Apply rotation/scale transforms, ensure the character faces -Y, center X and Y at 0.0, snap the lowest vertex/bounding box min_z strictly to Z = 0.0, and uniformly scale the character to a height of 1.80 meters.
3. Studio Presentation:
   - Build a 3-point studio lighting rig (Key, Fill, Rim area lights), a smooth neutral dark-charcoal floor/backdrop, and a 3/4 portrait camera aimed at the character's chest/head center.
   - Switch the viewport to Material Preview and take a viewport screenshot so I can inspect the textures, orientation, and lighting. Report the polygon count and bounding dimensions when done.
```

> Tip: If the imported mesh arrives rotated sideways (common with Y-up `.glb` exports), tell Claude during the screenshot check—or add *"Rotate +90° on X if the model imports lying flat"*—and Claude will auto-orient it.
