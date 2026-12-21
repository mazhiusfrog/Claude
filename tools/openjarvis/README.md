# OpenJarvis (local assistant)

Third-party: github.com/open-jarvis/OpenJarvis (Stanford, Apache 2.0). Installed 2026-12-21 on native Windows,
replacing our own small Jarvis (removed in 86055a1). Nothing of ours to maintain here, only setup notes.

## Use
Double-click `C:\Users\User\Desktop\OpenJarvis.bat` (copy: `OpenJarvis.bat` here). Opens http://localhost:5173 (API on :8000).
Close the window to stop. CLI: new PowerShell, `jarvis` (chat), `jarvis ask "..."`, `jarvis doctor`.

## Setup facts
- Code: `%LOCALAPPDATA%\OpenJarvis\src` (git clone, uv venv, Python 3.13). Shim: `%LOCALAPPDATA%\OpenJarvis\bin\jarvis.cmd`.
- Config: `C:\Users\User\.openjarvis\config.toml`: engine ollama, `default_model = "qwen3:8b"`, `security.profile = "personal"`,
  analytics off. Backup of the generated one: `config.toml.bak`.
- Ollama on Windows (winget). Models: qwen3:8b (5.2 GB, fits the RTX 3050 8 GB), qwen3.5:2b (installer's starter).
- Needs: VS 2022 Build Tools with VCTools (compiles the Rust extension), Node 24.
- Installed with the reviewed `install.ps1 -SkipService` (no auto-start task; that needs admin).

## Gotchas
- `jarvis gui` frontend needs npm >= 11.19; system npm is 11.9. Fixed by running
  `npx -y npm@11 install --no-audit --no-fund` in `src\frontend`. Re-run that after `install.ps1 -Force` updates.
- Not connected: Gmail/Calendar (`jarvis connect`). Hold off on the business Gmail; a small local model is easier to trick.
