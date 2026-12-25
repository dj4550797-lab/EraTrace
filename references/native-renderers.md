# Native production renderers

A copied style directory is not a finished video engine. Read `presets/unified_catalog.json` and distinguish verified MP4, adapter-ready, imported source and excluded entries. Do not count PixelFX effects as video styles or claim visual parity with a creator. Use an original example project, not an upstream demo presentation.

Install once (requires access to the public package registries; no account or paid API):
```sh
npm ci --prefix eratrace/web
npm ci --prefix eratrace/web/native-deps
python3 -m pip install playwright
python3 -m playwright install chromium
```
If using a compatible installed Chromium executable, set `ERATRACE_CHROMIUM` to its absolute path. Runtime capture blocks external network requests.

## Scene-level contract
Add to a timeline scene:
```json
{"id":"solar","duration_s":6,"text":"Illustrative solar energy output.","native_stage":{"entry_id":"ca:graph","spec":{"label":"Solar output","values":[2,4,3,7,9],"suffix":" kWh","dark":true}}}
```
Four native spec adapters: `ca:graph`, `ca:map-route`, `ca:breakdown`, `ca:minimalistic-graphics`. See editable examples in `examples/native_demos/`. Data values, labels and durations must pass validation. Native templates retain their authored portrait composition. Choose 9:16 for proper framing.

For `ev:` and `lo:` registered styles, write a new scene under the project's `native/` directory. Import the isolated upstream code via `/engine/` rather than reimplementing the renderer. Example: `examples/native_demos/glass_sensor/native/sensor.html`. Set `window.ERATRACE_SCENE` to an object with a `ready` promise and asynchronous `seek(seconds)` method. Original asset files may also be placed under `native/`; do not reference unlicensed or remote assets. The selected entry ID identifies the toolkit/style reference, not evidence of a visually verified implementation.

Run the main timeline, not a separate screenshot-only demo:
```sh
python3 -m eratrace render --project examples/native_demos/solar_output/project.json --out solar.mp4
```
No silent fallback if a native stage fails. Inspect the QA sheet and MP4, check labels/readability and motion, and only then add a gallery demo linked to the exact engine ID. Narration is optional; if TTS or voice assets are missing, explicitly label captions-only/silent audio. Use provided audio or installed local voice support for narrated production. Never promise high-end original character animation or 30-minute native rendering unless verified on the render host.
