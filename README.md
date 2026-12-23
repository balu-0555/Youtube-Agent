# Odd Hour Stories

A local-first studio for making original, narrated cartoons for YouTube Shorts, Instagram Reels and longer videos. The main workflow is **write → animate → revise one shot → export**. Start with [CLAUDE.md](CLAUDE.md) for the research brief, architecture, tests and known gaps.

This is a source snapshot. It excludes credentials, analytics, local installation folders, model weights, renders, voice recordings and private projects. The scripts under OddHourStories are original examples. No channel access is required.

## Windows development setup

Use Python 3.12, Node 24 with npm, Git, Chrome or Edge and a WebGL-capable system. From the repository root in PowerShell, create an isolated environment and fetch the two Python source dependencies.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
git clone https://github.com/sentien-labs/youtube-niche.git vendor/youtube-niche
git -C vendor/youtube-niche checkout d8f605c273e15cbdcb536ef8e4b076ef892172be
git clone https://github.com/Ryuki0x1/faceless-shorts.git vendor/faceless-shorts
git -C vendor/faceless-shorts checkout 8cef530b59dca8414c3fb4701a1d0997dbfa1b23
npm ci --prefix renderkit
python -m unittest test_cutroom test_story_editor test_odd_studio test_video_pipeline test_simple test_automation
```

For rendering, review model licenses and storage requirements first. Place kokoro-v1.0.onnx and voices-v1.0.bin from [Kokoro ONNX](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) in the repo root. Cache Whisper once and start Studio.

```powershell
python -c "from faster_whisper import WhisperModel; WhisperModel('base', device='cpu', compute_type='int8')"
python floor_studio.py
```

Open http://127.0.0.1:8770/ and select Animated story → My script. Paste OddHourStories/ThreeKnocks.txt. Dialogue uses a speaker name followed by a colon. Unlabelled lines are narration. To run an existing script you do not need Ollama or Gemini. Set STUDIO_CHROME if the browser is in a custom location.

For Idea mode install Ollama and pull qwen3:8b if the machine has enough memory. The writer can fall back to installed smaller models. Gemini is optional and sends writing prompts externally. Configure GEMINI_API_KEY in the local environment only. Verify provider availability, data policy and billing before use. Never commit keys or exported audience data.

The test suite uses synthetic voice and Foley fixtures. Some legacy features need excluded local assets such as the Floor13 sound library, pilot recordings or illustration weights. The current tests were run using the development machine's dependencies, not a fresh full install. Keep the server bound to loopback.

## Attribution

renderkit/upstream contains selected MIT source and license files from [Xbruza/ricksclips-style-kit](https://github.com/Xbruza/ricksclips-style-kit/tree/9bad86a505a5b34f11a7725319e6dc9b6263fb6d) and [mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts/tree/e3b817b6afc6cd413466d43f11ba31209e034bbf). Preserve their notices. Other dependencies and model files have their own terms.
