<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/plan-dark.svg">
  <img alt="Baptiste Teulier. I build software to survey, design and cost solar farms. Topographic plan of a solar farm, crossed by section line A-A'." src="assets/plan-light.svg" width="100%">
</picture>

I build desktop software for **solar energy** and **mapping**. My tools take a site from raw terrain data to a drawing, a study or a cost estimate. On the side, I'm building a video editor, a climate atlas and a few games on my free time.

## From field to file

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/section-dark.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/section-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/section-animated-dark.svg">
  <img alt="Animated section A-A' of the same site, in five steps: prospect, survey, design, simulate, cost." src="assets/section-animated-light.svg" width="100%">
</picture>

Most of these tools live in private repositories. Here is what they do:

| Step | Tools |
|---|---|
| **Prospect** | Large-scale land search that weighs parcels, environmental constraints and distance to the power grid |
| **Survey** | LiDAR data processing: point clouds turned into 3D terrain, buildings and vegetation for SketchUp, plus GIS layers aligned to true north |
| **Design** | Automatic fire-access roads, panel layout and cross-sections |
| **Simulate** | Setbacks from trees and buildings, glare on roads and neighbours, agrivoltaics |
| **Cost** | Collective self-consumption, battery sizing in 15-minute steps, local taxes, carbon footprint |

## AI development

I build AI tools that run entirely on my own laptop, on an 8 GB GPU:

- **Assistant**: chat over documents and images, with specialised agents that split a goal into tasks and work through them.
- **Voice**: text-to-speech, and dictation that works in any Windows application.
- **Benchmarks**: my own test sets for comparing models, quantisations and reasoning settings on real work such as emails, long PDFs and code.
- **Training**: training open-source models for specific tasks.
- **Integration**: building these models into my own tools.

## Open projects

- **[LibreStory](https://github.com/BaptisteT31/LibreStory)**: open-source video editor for Windows, in C++. It imports, cuts, plays and exports; it is still in development and has no installer yet.
- **[TerraDynamics](https://github.com/BaptisteT31/TerraDynamics)**: climate atlas that runs locally, with a 3D globe. It compares two models and two temperature scenarios from 2070 to 2100.
- **[GNU LibreDWG](https://github.com/LibreDWG/libredwg/pulls?q=is%3Apr+author%3ABaptisteT31+is%3Amerged)**: contributor to the open-source C library that reads and writes DWG files. My work covers DXF import and export, geometry, text encoding, previews and the API.
- **[Elite Plinko](https://baptistet31.github.io/Elite-Plinko/)**: arcade game in the browser. The secret to winning? Don't play.

| [TerraDynamics](https://github.com/BaptisteT31/TerraDynamics) | [Elite Plinko](https://baptistet31.github.io/Elite-Plinko/) |
|---|---|
| <img alt="TerraDynamics: a rotating globe of air temperature, year by year from 2070 to 2100" src="assets/terradynamics.webp" width="100%"> | <img alt="Elite Plinko: coins falling through the pegs of the board" src="assets/elite-plinko.webp" width="100%"> |

## 2026

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/year-dark.svg">
  <img alt="2026, as of December 29: 2,401 contributions on GitHub, 204 days with at least one contribution, longest streak of 27 days. One ray per day around a sun." src="assets/year-light.svg" width="100%">
</picture>

## What I use

- **Computation and GIS**: Python, NumPy, Shapely, Rasterio, PDAL, PostGIS, HiGHS
- **Interfaces**: PyQt, React, TypeScript, Tauri
- **SketchUp plugins**: Ruby
- **AI**: llama.cpp, PyTorch, Qwen, Whisper, Open WebUI
- **Native**: C++, Rust, C
