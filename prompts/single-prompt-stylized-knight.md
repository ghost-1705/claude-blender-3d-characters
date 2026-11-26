# Single Prompt: Stylized Chibi Knight ("Sir Pip")

**Mode:** 100% Local Procedural `bpy` (no external AI mesh API key needed).

## Prompt to Copy & Paste into Claude

```text
Clear the default scene in Blender and build a complete stylized chibi 3D knight character ("Sir Pip") using bpy, facing -Y and standing on Z = 0 at roughly 1.3m total height (heroic chibi proportions: oversized helmet head ~40% of height, compact armored torso, short sturdy limbs).

Include all of the following in one execution plan:
1. Anatomy & Gear (organized in collection "ChibiKnight_Character" under "SirPip_Root"):
   - Helmeted Head: rounded steel sallet/bucket helmet with a hinged visor slit, glowing warm amber eyes peeking through, and a vibrant crimson feather plume curving back from the crest.
   - Torso & Cape: breastplate with golden trim, brown leather belt with brass buckle, and a flowing triangular crimson cloth cape angled slightly backward.
   - Limbs: shoulder pauldrons, stubby armored gauntlets, rounded greaves, and chunky boots planted flat at Z = 0.
   - Props: a stylized broadsword (crossguard, leather grip, pommel, beveled blade) held in the right hand, and a heater shield with a gold emblem on the left forearm.
2. PBR Materials (compatible with Blender 4.x Principled BSDF):
   - Brushed_Steel (metallic 0.9, roughness 0.28)
   - Royal_Gold_Trim (metallic 0.95, roughness 0.22)
   - Crimson_Cloth (fabric sheen, roughness 0.8)
   - Worn_Leather (dark brown, roughness 0.65)
   - Eye_Ember (warm emissive amber, strength 5.0)
3. Posing & Armature:
   - Create a basic Armature ("SirPip_Rig") or pose the weapon/shield arms in a confident ready stance (sword angled forward-up, shield raised slightly across the chest).
4. Studio Lighting, Camera & Visual Check:
   - Set up a dark slate curved studio backdrop, dramatic 3-point lighting (warm key light, cool blue rim light, soft fill), and a portrait camera framing the whole knight.
   - Switch viewport shading to Material Preview, capture a viewport screenshot, and fix any intersecting props or floating boots.
```
