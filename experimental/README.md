# Experimental & Optional Skills

Skills that are specialized, experimental, or tied to specific tools. They are excluded from the active 15-skill plugin catalog (`skills/`) to keep startup prompt budgets lean.

Copy any folder into `~/.claude/skills/` or `<repo>/.agents/skills/` to use it:

```bash
cp -r experimental/skills/<name> ~/.agents/skills/
```

| Skill | What it does |
|---|---|
| [avatar](skills/avatar/) | Agent robot avatar saved in HQ and opened as an interactive page for Personal Corp live classes |
| [daily-retro](skills/daily-retro/) | Every evening reads your agents' logs, lists what was done and left open, closes tails |
| [fable-ruki-agenty](skills/fable-ruki-agenty/) | Manual orchestration mode: specs in issues, execution delegated to subagents |
| [make-3d](skills/make-3d/) | 3D variants in isolated scene copies, matching image sheets, human pick, transfer to canon |
| [make-landing](skills/make-landing/) | Reference-led design variants with frozen concepts, gallery, human pick, and second round |
| [reverse-any-video](skills/reverse-any-video/) | Rebuild any video frame by frame as an editable HyperFrames project, locally and offline (Apache-2.0) |
| [sdlc-milestones](skills/sdlc-milestones/) | Six Anthropic AI-Native SDLC stages with committed artifacts (`intent.md`, `spec.md`, `plan.md`, PR) and human gates |
| [seo-audit](skills/seo-audit/) | Cross-checked SEO audit with anonymized auditors, two blind critics, live verification, and 3 fix PRs |
| [tg-bot-ops](skills/tg-bot-ops/) | Operations playbook for Telegram bots and agent gateways |
