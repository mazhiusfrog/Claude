# OpenJarvis (local assistant)

Third-party: github.com/open-jarvis/OpenJarvis (Stanford, Apache 2.0). Installed 2026-12-21 on native Windows,
replacing our own small Jarvis (removed in 86055a1). Nothing of ours to maintain here, only setup notes.

## Status
Parked 2026-12-21: works, but too slow on the RTX 3050 for the user; they use Claude instead. Still installed. Options if revisited: qwen3.5:4b (fits fully on GPU), or uninstall (~20 GB: OpenJarvis, Ollama + models, VS Build Tools).

## Use
Double-click `C:\Users\User\Desktop\OpenJarvis.bat` (copy: `OpenJarvis.bat` here). Opens http://localhost:5173 (API on :8000).
Close the window to stop. CLI: new PowerShell, `jarvis` (chat), `jarvis ask "..."`, `jarvis doctor`.

## Setup facts
- Code: `%LOCALAPPDATA%\OpenJarvis\src` (git clone, uv venv, Python 3.13). Shim: `%LOCALAPPDATA%\OpenJarvis\bin\jarvis.cmd`.
- Config: `C:\Users\User\.openjarvis\config.toml`: engine ollama, `default_model = "qwen3.5:9b-q4_K_M"`, `security.profile = "personal"`,
  analytics off. Backup of the generated one: `config.toml.bak`.
- Ollama on Windows (winget). Model: qwen3.5:9b-q4_K_M (6.6 GB; at 16K context runs 86% GPU / 14% CPU, ~1 min first answer). Older qwen3:8b removed 2026-12-21.
- Needs: VS 2022 Build Tools with VCTools (compiles the Rust extension), Node 24.
- Installed with the reviewed `install.ps1 -SkipService` (no auto-start task; that needs admin).

## Gotchas
- `jarvis gui` frontend needs npm >= 11.19; system npm is 11.9. Fixed by running
  `npx -y npm@11 install --no-audit --no-fund` in `src\frontend`. Re-run that after `install.ps1 -Force` updates.
- Not connected: Gmail/Calendar (`jarvis connect`). Hold off on the business Gmail; a small local model is easier to trick.
- If `C:\Users\User\.ollama` is deleted, the Ollama app stops starting its server (missing id_ed25519). Fix: `winget install --id Ollama.Ollama -e --force`; models must be pulled again.
- GPU speech (faster-whisper) failed with "cublas64_12.dll is not found": the venv had no CUDA libraries. Fixed 2026-12-21:
  `uv pip install --python .venv\Scripts\python.exe nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"` in `src`, and OpenJarvis.bat
  puts `.venv\Lib\site-packages\nvidia\*\bin` on PATH. `uv sync` / `install.ps1 -Force` removes these packages: re-run the install after.
