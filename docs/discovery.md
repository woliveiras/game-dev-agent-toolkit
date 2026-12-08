# Local discovery evidence

Observed on December 8, 2026. These details describe the test machine. Use the versions and paths appropriate to your own environment.

| Capability | Observation |
| --- | --- |
| Host | macOS 27.2.1, arm64 |
| Godot editor | 4.7.2.stable.official.ed1daf0bf, installed as an application bundle outside PATH |
| Export | Matching Web single-thread debug/release and Android templates present |
| Codex | CLI 0.171.0 on PATH, with non-interactive execution and structured events |
| Skills | Existing user skills in the standard user discovery directory, project skills in repository-local directories, bundled system skills and configured model preferences |
| Scripting | System Python 3.9.6, Git and unzip available |
| Image tooling | macOS screen capture present. ImageMagick, FFmpeg and Xvfb absent from PATH. The toolkit captures the Godot viewport. |
| Existing conventions | Project-local AGENTS.md, project skills and Godot headless scene tests observed in local game development projects |

The installer uses the command directory already on this machine's PATH and the supported user skill directory. It does not need shell startup or Codex configuration changes. For reproduction on a different host, start with the doctor command and record the renderer and export target with your evidence.
