# Agent Skill

The installable skill package lives at `skill/test-gap`. It includes `SKILL.md`, UI metadata in `agents/openai.yaml`, focused resources, and wrapper scripts.

Install from a source checkout:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install-codex-skill.ps1 -Overwrite
```

Install after installing the CLI package:

```sh
test-gap init-skill ~/.codex/skills/test-gap --agent codex --overwrite
```

Restart Codex after installing. Agents should use test-gap before broad test-writing tasks, avoid shallow coverage farming, and compare before/after risk.

