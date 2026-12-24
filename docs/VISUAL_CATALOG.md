# EraTrace Visual Preset Catalog

Every preset listed below is backed by real, executable local rendering code in `eratrace/renderer/`.

## Honest Count Summary

| Metric | Count |
| --- | --- |
| Visual Categories | **19** |
| Implemented Executable Presets | **57** |
| Render-Verified Presets (in local CI) | **19** |
| Long-Term Catalog Target (Roadmap) | 500+ (remaining: 443) |

> **Honesty Note:** EraTrace never invents style counts. Presets are marked `render_verified` only after an actual frame is rendered and checked by our verification pipeline.

## Implemented Presets by Category

### 2D Cartoon Storytelling (`2d_cartoon`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `cartoon_sunlit_fable` | Sunlit Fable | `cairo` | `render_verified` | `TwoShot` | Warm rounded 2D storybook cartoon with ink outlines, soft clouds, and articulated cast. |
| `cartoon_midcentury_city` | Mid-Century Street | `cairo` | `executable` | `SideTracking` | Editorial mid-century 2D streetscape with crisp geometric architecture and warm palette. |
| `cartoon_bold_comedy` | Bold Comedy Stage | `cairo` | `executable` | `SnapZoom` | High-energy saturated cartoon look built for snappy comedic timing and reaction shots. |

### Realistic 3D Animation (`realistic_3d`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `r3d_architectural_day` | Architectural Daylight | `proj3d` | `render_verified` | `Crane` | Procedural shaded 3D plaza with directional sunlight, ground shadows, and atmospheric haze. |
| `r3d_studio_obsidian` | Studio Obsidian | `proj3d` | `executable` | `RisingSpiral` | Clean dark product-film 3D stage with rim-lit monolithic geometry and crisp reflections. |
| `r3d_golden_coast` | Golden Coast | `proj3d` | `executable` | `DollyOut` | Sunset-lit procedural 3D coastal environment with warm specular planes and calm fog. |

### Stylized 3D Animation (`stylized_3d`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `s3d_vinyl_village` | Vinyl Toy Village | `proj3d` | `render_verified` | `DollyIn` | Charming painted 3D town blocks with crisp ink contours and saturated daylight sky. |
| `s3d_bean_world` | Pastel Toybox | `proj3d` | `executable` | `Follow` | Playful low-poly stylized world designed for crisp storytelling shorts. |
| `s3d_cobalt_diorama` | Night Diorama | `proj3d` | `executable` | `CraneOut` | Moonlit stylized 3D miniature town glowing with warm golden window accents. |

### Ink Illustration (`ink_illustration`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `ink_sepia_chronicle` | Sepia Chronicle | `cairo` | `render_verified` | `Pan` | Cross-hatched fountain-pen illustration on warm aged rag paper. |
| `ink_sumi_monochrome` | Sumi Wash | `cairo` | `executable` | `PushIn` | Minimalist brush-and-wash monochrome ink landscape with vermilion seal accent. |
| `ink_editorial_hatch` | Editorial Hatch | `cairo` | `executable` | `SCurveTracking` | Magazine-style fine pen linework with selective accent color washes. |

### Archive Documentary (`archive_documentary`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `doc_newsreel_silver` | Silver Newsreel | `cairo` | `render_verified` | `PushIn` | High-contrast archival documentary look with film grain, date cards, and measured pans. |
| `doc_warm_vellum` | Archival Vellum | `cairo` | `executable` | `DollyOut` | Warm museum-dossier aesthetic suited to historical biographies and primary sources. |
| `doc_classified_slate` | Classified Dossier | `cairo` | `executable` | `Pan` | Investigative slate briefing style with clean evidence highlights and timestamp overlays. |

### Stickman Animation (`stickman`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `stick_minimal_paper` | Minimal Line Paper | `cairo` | `render_verified` | `TwoShot` | Crisp articulated stickman figures on warm cream paper for high-clarity explainers. |
| `stick_chalk_noir` | Chalkboard Noir | `cairo` | `executable` | `DollyIn` | White/gold chalk stickman storytelling on deep slate board for mystery & philosophy. |
| `stick_vibrant_explainer` | Vibrant Explainer | `cairo` | `executable` | `DollyIn` | Clean modern stickman explainer with bright callout badges and snappy motion. |

### Paper Cutout Animation (`paper_cutout`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `paper_warm_craft` | Warm Craft Layers | `cairo` | `render_verified` | `DollyIn` | Multi-layered torn-paper diorama with soft drop shadows and tactile craft grain. |
| `paper_night_lantern` | Lantern Paper Night | `cairo` | `executable` | `DollyIn` | Shadowbox paper cutout bathed in indigo sky and glowing warm lantern accents. |
| `paper_folk_pastel` | Folk Pastel Cutout | `cairo` | `executable` | `DollyIn` | Soft matte pastel paper layers crafted for gentle fables and family storytelling. |

### Horror Animation (`horror`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `horror_crimson_mist` | Crimson Mist | `cairo` | `render_verified` | `PendulumSwing` | Atmospheric silhouette horror with drifting crimson fog, flickering lamp, and deep vignette. |
| `horror_moonlit_corridor` | Moonlit Corridor | `cairo` | `executable` | `GroundSkim` | Cold lunar fog and trembling silhouette framing built for folklore suspense tales. |
| `horror_crt_signal` | Late-Night CRT | `cairo` | `executable` | `POV` | Analog phosphor CRT broadcast horror aesthetic with scanlines and static noise. |

### Scientific Visualization (`scientific_viz`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `sci_orbital_cobalt` | Orbital Cobalt | `cairo` | `render_verified` | `PushIn` | Clean orbital mechanics, telemetry arcs, vector plots, and crisp data callouts. |
| `sci_quantum_grid` | Quantum Grid | `cairo` | `executable` | `Pan` | Mathematical harmonic waves, coordinate grids, and glowing parametric curves. |
| `sci_botanical_clean` | Clean Lab White | `cairo` | `executable` | `DollyIn` | High-clarity light textbook visualization ideal for classrooms and explainers. |

### Geography & Animated Maps (`maps_geography`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `map_cartographic_atlas` | Cartographic Atlas | `cairo` | `render_verified` | `SCurveTracking` | Parchment-and-sage atlas map with animated route arcs, compass rose, and location pins. |
| `map_tactical_night` | Night Telemetry Map | `cairo` | `executable` | `OverheadDive` | Dark geopolitical briefing map with crisp coastlines, glowing routes, and vector labels. |
| `map_terrain_relief` | Warm Relief Map | `cairo` | `executable` | `DollyIn` | Layered topographic elevation contours suited to ancient migrations and trade routes. |

### Motion Graphics (`motion_graphics`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `mg_swiss_kinetic` | Swiss Kinetic | `cairo` | `render_verified` | `SnapZoom` | Bold modernist grid, crisp geometric shapes, and purposeful kinetic typography. |
| `mg_editorial_amber` | Editorial Amber | `cairo` | `executable` | `PushIn` | High-contrast editorial documentary graphics with amber rules and clean bars. |
| `mg_midnight_signal` | Midnight Signal | `cairo` | `executable` | `WhipPan` | Energetic tech explainer motion graphics with sleek geometric transitions. |

### Whiteboard Animation (`whiteboard`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `wb_classroom_marker` | Classroom Marker | `cairo` | `render_verified` | `Pan` | Clean dry-erase whiteboard sketches with progressive stroke reveals and marker accents. |
| `wb_blueprint_chalk` | Blueprint Draft | `cairo` | `executable` | `DollyIn` | Architectural white-line drafting board with precision grid and callouts. |
| `wb_notebook_sketch` | Dot-Grid Notebook | `cairo` | `executable` | `DollyIn` | Warm dot-grid bullet journal aesthetic with crisp pen diagrams. |

### Pixel Art (`pixel_art`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `px_16bit_meadow` | 16-Bit Meadow | `pixel` | `render_verified` | `SideTracking` | True pixel-buffer retro scene with stepped palette, dithering, and animated sprite FX. |
| `px_cyber_alley` | Neon Alley 16-Bit | `pixel` | `executable` | `Follow` | Rain-slicked retro cyberpunk pixel street with glowing sign reflections and rain pixels. |
| `px_gameboy_classic` | Pocket Mono Green | `pixel` | `executable` | `DollyIn` | Authentic 4-shade handheld LCD green pixel aesthetic with crisp pixel typography. |

### Stop Motion (`stop_motion`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `sm_clay_hearth` | Clay Hearth | `cairo` | `render_verified` | `TwoShot` | Stepped 12fps clay-and-craft stop motion aesthetic with soft shadows and tactile grain. |
| `sm_cardboard_stage` | Cardboard Theater | `cairo` | `executable` | `DollyIn` | Corrugated kraft-cardboard puppet theater shot on twos with warm stage light. |
| `sm_felt_forest` | Felt Forest | `cairo` | `executable` | `DollyIn` | Cozy wool-felt diorama look with gentle stepped motion and muted woodland colors. |

### Isometric Animation (`isometric`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `iso_metro_transit` | Metro Transit Grid | `proj3d` | `render_verified` | `Pan` | Crisp isometric 2.5D city block infrastructure with layered cubes and subtle shadows. |
| `iso_desert_citadel` | Desert Citadel | `proj3d` | `executable` | `DollyIn` | Warm sandstone isometric settlement lit by crisp overhead desert sun. |
| `iso_green_lab` | Eco Tech Campus | `proj3d` | `executable` | `DollyIn` | Clean futuristic dark-teal isometric campus highlighting energy and systems flows. |

### Cinematic Environments (`cinematic_env`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `env_dusk_bridge` | Dusk River Bridge | `cairo` | `render_verified` | `DollyOut` | Wide painterly dusk landscape featuring arched bridge, glowing lanterns, and water reflections. |
| `env_alpine_dawn` | Alpine Dawn | `cairo` | `executable` | `CraneOut` | Layered misty mountain peaks rising under coral morning sky with drifting clouds. |
| `env_rain_neon_street` | Rainy Dusk Street | `cairo` | `executable` | `GroundSkim` | Atmospheric rain streaks, wet ground reflections, and moody evening streetlights. |

### Historical Reconstruction (`historical_recon`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `hist_terracotta_citadel` | Terracotta Citadel | `cairo` | `render_verified` | `Crane` | Warm sunbaked brick reconstruction for ancient civilization and archaeology stories. |
| `hist_classical_marble` | Classical Agora | `cairo` | `executable` | `LowAngle` | Sunlit colonnade and terraced courtyard suited to classical history explainers. |
| `hist_maritime_harbor` | Maritime Harbor | `cairo` | `executable` | `Pan` | Atmospheric historical port scene framed for trade-route and exploration narratives. |

### Anime-Inspired Original (`anime_inspired`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `anime_autumn_town` | Autumn Bridge Town | `cairo` | `render_verified` | `RisingSpiral` | Painterly cel-style autumn riverside town with warm lanterns, falling leaves, and glowing sky. |
| `anime_starlit_rooftop` | Starlit Rooftop | `cairo` | `executable` | `CloseUp` | Deep twilight blue sky studded with crisp stars and glowing wind-swept highlights. |
| `anime_azure_horizon` | Azure Horizon | `cairo` | `executable` | `FPV` | Crisp sunlit cumulus clouds over rolling green hills with bold original cel silhouettes. |

### Original Hybrid Styles (`hybrid_original`)

| ID | Name | Engine | Status | Default Camera | Description |
| --- | --- | --- | --- | --- | --- |
| `hyb_2d_in_3d_town` | 2D Cast in 3D Town | `proj3d` | `render_verified` | `Follow` | Expressive flat 2D outlined character cards gliding inside a sunlit procedural 3D town. |
| `hyb_ink_and_telemetry` | Ink & Telemetry | `cairo` | `executable` | `DollyIn` | Aged archival paper meets crisp vector telemetry overlays and animated paths. |
| `hyb_paper_and_orbit` | Paper & Orbit | `cairo` | `executable` | `DollyIn` | Tactile shadowbox paper terrain crowned with glowing scientific orbital diagrams. |
