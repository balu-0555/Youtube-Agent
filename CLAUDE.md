# Research brief for Claude

## What the creator wants

Odd Hour Stories is a faceless English-language channel aimed at a global audience. The goal is original animated stories that people finish watching. The creator likes the current cartoon look, narration and voice-to-action timing. The biggest complaint is weak writing. Preserve what works while investigating better stories and more accurate physical action.

Ricks Clips (@RicksClips3000) is a reference for pacing and visual storytelling. Develop original stories, characters and staging. The audience should see a character do the thing they hear about. A sequence of zooming stills with captions was rejected. Aim for a surprising first action, an understandable motive, a fair clue and an earned payoff. Avoid generic moral lessons and artificial cliffhangers. Support self-contained stories and continuing episodes. Target at least 60 seconds for vertical shorts and four minutes for landscape. The renderer currently follows speech duration and can fall short.

The creator wants one simple editor. They enter an idea or script, optionally choose genre and narrator, animate, watch, change an individual line or shot, and download. They review every release. Do not publish, contact anyone, upload private materials or spend credits without explicit authorization.

## Code map

- Start at floor_studio.py. It imports studio.py (Flask app, local queue, status and media) and registers additional routes. The active homepage and editor live together in simple.html. Older studio.html, room.html and producer routes remain for compatibility. room_front.js and room_panel.html are earlier source fragments. The live UI currently embeds their content in simple.html.
- POST /animation/story in animation_routes.py routes Idea through story_editor.compose, producer_routes.generate or room_api.gemini. My script bypasses writing. story_pass.py checks repetition and filler. These are heuristics. Read the current model selection and prompts before recommending a replacement.
- story_movie.py parses lines, casts voices, creates beats and assembles the film. performance.py uses Kokoro and local Whisper. scene_cut.direct controls delivery. Read renderkit/animate.mjs and renderkit/story.js for offline Chrome, Three.js, character drawing, camera, captions, and prop logic. The older tunnel.js is the bespoke 15-second pilot. Do not make a new JS file per story.
- GET and POST /cutroom/<key> in room_api.py power scene editing. The distinct prefix avoids collisions with the older /room routes. scene_cut.recut builds a separate child project, fixes shot timing, changes selected audio and captions and reuses original source frames. FFmpeg encodes the whole output. Do not overwrite a parent cut. A significant change in dialogue length can require a full rewrite.
- release_notes.py creates the caption, hashtags and posting suggestion. CSV import accepts hour_utc and engagement_rate. Default time slots are experiments, not measured audience peaks. Distinguish Instagram from YouTube when researching analytics.
- Jobs live under exports/<id>. Useful artifacts include project.json, lines.json, words.json, movie.json, frames, voice.wav, captions.srt, video.mp4 and package.zip. These are local-only. No previous render is required to read the code.

## Evidence and open problems

ThreeKnocks.txt and OneHour.txt were human-directed examples. The 60-second test was scripted, not proof of autonomous writing quality. A browser test replaced shot 19 in Three Knocks. 1,354 of 1,440 source frames and all narration samples outside the edit stayed identical. Original render assets are excluded. The Gemini adapter has mock coverage only. Qwen3 8B had not completed a local test at handoff. Smaller models repeated dialogue, invented characters and lost user endings. An earlier visual parser interpreted police catching someone as a ball game. The rule was patched but similar failures remain.

## Suggested research order

1. Benchmark the writer on fresh premises across genres. Compare local models and optional free-tier APIs for premise fidelity, first-three-second curiosity, clear character knowledge, causal action, satisfying endings, spoken timing, latency and cost. Include failures. Check the YouTube Agent Skill project for useful evaluation methods. Hook scores cannot establish retention.
2. Investigate a validated scene plan with persistent characters, ownership of props, locations, emotions, spatial relations and explicit actions. Current keyword rules and small prop library cause repetitive or incorrect shots. Suggest a fallback visible to the editor when a requested action cannot be animated. Do not generate and execute arbitrary model code.
3. Test long-form continuity, per-shot revision boundaries, series memory, consistent cast, and natural prosody. Check older projects missing cached frames, changed line lengths and edits involving multiple characters.
4. Recommend a small, prioritized set of changes with supporting primary sources, affected files, tests, local hardware requirements and tradeoffs. Baseline hardware is a Windows laptop with 16 GB RAM, Ryzen 5 5500U and integrated Radeon graphics. Preserve local rendering and practical resource limits. No raw personal data is needed for this analysis.
