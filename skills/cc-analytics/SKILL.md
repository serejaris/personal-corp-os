---
name: cc-analytics
description: Use when the user asks for a Claude Code usage report or wants to see what projects were worked on. Triggers on "аналитика", "статистика claude", "cc stats", "weekly report", "что делал".
---

# Claude Code Usage Report

Generate an HTML usage report from `~/.claude/history.jsonl`.

## Data Sources

- **History:** `~/.claude/history.jsonl` prompts with timestamps and project paths
- **Git:** Remote URLs and commit counts per project

## Generation Script

Run this Python script to collect data and print JSON for the report:

```python
import html
import json
import os
import subprocess
from datetime import datetime, timedelta
from collections import defaultdict

def get_git_info(path, days):
    if not os.path.isdir(path) or not os.path.exists(os.path.join(path, '.git')):
        return None, 0
    try:
        result = subprocess.run(['git', '-C', path, 'remote', 'get-url', 'origin'],
                                capture_output=True, text=True, timeout=5)
        remote = result.stdout.strip() if result.returncode == 0 else None
        if remote:
            remote = remote.replace('git@github.com:', 'github.com/').replace('.git', '').replace('https://', '')

        since = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        result = subprocess.run(['git', '-C', path, 'rev-list', '--count', f'--since={since}', 'HEAD'],
                                capture_output=True, text=True, timeout=5)
        commits = int(result.stdout.strip()) if result.returncode == 0 else 0
        return remote, commits
    except Exception:
        return None, 0

def make_bar(value, max_val, width=40):
    filled = int((value / max_val) * width) if max_val else 0
    return '█' * filled

# Parse history
history = []
with open(os.path.expanduser('~/.claude/history.jsonl'), 'r') as f:
    for line in f:
        try:
            history.append(json.loads(line))
        except Exception:
            pass

# Filter last N days (default 7)
days = 7
now = datetime.now()
start = now - timedelta(days=days)
cutoff = start.timestamp() * 1000
home = os.path.expanduser('~')

projects = defaultdict(lambda: {'prompts': [], 'days': set()})
active_days = set()
for entry in history:
    ts = entry.get('timestamp', 0)
    if ts >= cutoff:
        project = entry.get('project', 'unknown')
        day = datetime.fromtimestamp(ts / 1000).strftime('%Y-%m-%d')
        projects[project]['prompts'].append(entry)
        projects[project]['days'].add(day)
        active_days.add(day)

# Collect data
results = []
total_commits = 0
for project, data in projects.items():
    remote, commits = get_git_info(project, days)
    total_commits += commits
    if project == home:
        short_path = '~'
    elif project.startswith(home + os.sep):
        short_path = '~' + project[len(home):]
    else:
        short_path = project
    if remote:
        safe_remote = html.escape(remote, quote=True)
        remote_link_or_folder = f'<a href="https://{safe_remote}">{safe_remote}</a>'
    else:
        remote_link_or_folder = html.escape(short_path)
    results.append({
        'name': os.path.basename(project) or short_path,
        'folder': short_path,
        'remote': remote,
        'remote_link_or_folder': remote_link_or_folder,
        'prompts': len(data['prompts']),
        'days': len(data['days']),
        'commits': commits
    })

results.sort(key=lambda x: -x['prompts'])
max_prompts = results[0]['prompts'] if results else 1
for r in results:
    r['bar'] = make_bar(r['prompts'], max_prompts)

payload = {
    'summary': {
        'start_date': start.strftime('%Y-%m-%d'),
        'end_date': now.strftime('%Y-%m-%d'),
        'projects': len(results),
        'prompts': sum(r['prompts'] for r in results),
        'commits': total_commits,
        'days': len(active_days)
    },
    'projects': results
}
print(json.dumps(payload, ensure_ascii=False, indent=2))
```

## HTML Template

Use terminal aesthetic with ASCII box-drawing for the header, `$ command --flags` section headers, and an ASCII bar chart using `█` characters:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>claude-analytics</title>
  <style>
    body {
      font-family: 'SF Mono', 'Monaco', 'Inconsolata', monospace;
      background: #0d0d0d;
      color: #b0b0b0;
      font-size: 14px;
      line-height: 1.6;
      padding: 24px;
    }
    .container { max-width: 900px; margin: 0 auto; }
    .header { color: #6a9955; margin-bottom: 24px; }
    .dim { color: #555; }
    .bright { color: #e0e0e0; }
    .cyan { color: #4ec9b0; }
    .orange { color: #ce9178; }
    .row {
      display: grid;
      grid-template-columns: 24px 200px 1fr 80px 80px 60px;
      gap: 8px;
      padding: 6px 0;
      border-bottom: 1px solid #1a1a1a;
    }
    .row:hover { background: #141414; }
    a { color: #555; text-decoration: none; }
    a:hover { color: #888; }
    .stat-box { display: inline-block; margin-right: 32px; }
    .stat-value { font-size: 28px; color: #e0e0e0; }
    .stat-label { color: #555; font-size: 12px; }
  </style>
</head>
<body>
  <div class="container">
    <pre class="header">
┌─────────────────────────────────────────────────────────────────┐
│   ██████╗██╗      █████╗ ██╗   ██╗██████╗ ███████╗              │
│  ██╔════╝██║     ██╔══██╗██║   ██║██╔══██╗██╔════╝              │
│  ██║     ██║     ███████║██║   ██║██║  ██║█████╗                │
│  ██║     ██║     ██╔══██║██║   ██║██║  ██║██╔══╝                │
│  ╚██████╗███████╗██║  ██║╚██████╔╝██████╔╝███████╗              │
│   ╚═════╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚═════╝ ╚══════╝              │
│   Usage Report                                                  │
│   {start_date} .. {end_date}                                    │
└─────────────────────────────────────────────────────────────────┘
</pre>

    <p class="dim">$ cc-analytics --summary</p>
    <div class="stats">
      <div class="stat-box"><div class="stat-value">{projects}</div><div class="stat-label">projects</div></div>
      <div class="stat-box"><div class="stat-value">{prompts}</div><div class="stat-label">prompts</div></div>
      <div class="stat-box"><div class="stat-value">{commits}</div><div class="stat-label">commits</div></div>
      <div class="stat-box"><div class="stat-value">{days}</div><div class="stat-label">days</div></div>
    </div>

    <p class="dim">$ cc-analytics --projects</p>
    <div class="row dim">
      <span>#</span><span>project</span><span>remote / folder</span><span>prompts</span><span>commits</span><span>days</span>
    </div>
    <!-- Repeat per project -->
    <div class="row">
      <span class="dim">{idx}</span>
      <span class="bright">{name}</span>
      <!-- Render link only when remote is present, otherwise {folder} -->
      <span>{remote_link_or_folder}</span>
      <span class="cyan">{prompts}</span>
      <span class="orange">{commits}</span>
      <span class="dim">{days}</span>
    </div>

    <p class="dim">$ cc-analytics --chart</p>
    <pre>{name:<16} {bar} {prompts}</pre>
  </div>
</body>
</html>
```

## Usage

1. Run the Python script to collect JSON data
2. Fill the HTML template with `summary` and `projects`
3. Save to `~/claude-analytics.html`
4. Open in browser: `open ~/claude-analytics.html`

## Customization

- **Period:** Change `days = 7` to desired range
- **Output path:** Change save location
- **Colors:** Adjust colors in the `<style>` block
- **Columns:** Add/remove metrics in grid
