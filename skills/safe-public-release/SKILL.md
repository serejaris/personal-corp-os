---
name: safe-public-release
description: >-
  Prepare and publish private, vendor, or mixed artifacts into a public repo or
  registry through an allowlist-first pipeline: owner issue tree, provenance
  inventory, license and security gates, clean package, approval dry run, and
  fresh-clone smoke. Triggers on "open source this" or "опенсорсни". Not for
  upstream bugfix PRs, vulnerability disclosure, or creating a private corp-*
  department.
---

# Safe Public Release

Turn a private, vendor, runtime-generated, or mixed artifact into a clean public package without leaking secrets, private state, or restricted material.

Pipeline:

```text
owner issue tree -> intent -> inventory -> provenance -> license -> allowlist -> clean package -> security/privacy -> docs -> approval -> publish -> fresh public verification -> maintenance
```

The process is **allowlist-first**. Never copy a whole private or runtime directory and rely on denylist cleanup.

## Hard safety boundary

Before creating a public repo, changing visibility, pushing a release, or publishing to a registry:

1. Complete the owner issue tree, inventory, and release manifest.
2. Reach `PACKAGE-READY` with zero provenance, license, or security blockers.
3. Show the approver the release dry run.
4. Receive explicit approval for the exact public target and artifact set.

Requests to "prepare" or "review" authorize analysis and internal artifacts only, never public publication.

## Not for

- **Upstream bugfix PR**: use the repo PR workflow and regression tests.
- **Vulnerability disclosure**: use the vendor private security channel.
- **Tool evaluation**: route to the runtime owner. Evaluation grants no redistribution rights.
- **Creating a private `corp-*` department**: use `corp-new`.
- **Ordinary public edit**: when the source is already public, self-authored, clearly licensed, and free of private state, use the normal repo workflow.

## Setup

Resolve settings from user input, project instructions, then defaults:

```markdown
## Safe Public Release Config

- internal_owner_repo: owner/corp-opensource-or-project
- public_github_account: your-github-handle
- staging_root: /tmp/safe-public-release
- allowed_public_licenses: MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause
- secret_scanners: gitleaks, trufflehog
- private_markers: private-, corp-
- approval_mode: explicit-before-publish
```

Missing optional scanners do not stop preparation. Record the gap, set `BLOCKED-SECURITY` with `unblock_event: equivalent manual and repository-native checks completed`, and keep publication blocked until those checks pass. Never report an unrun scan as passed.

## Status model

Hold one current status:
- **Progress**: `DISCOVERED`, `INVENTORY`, `PROVENANCE-CLEARED`, `LICENSE-CLEARED`, `SECURITY-CLEARED`, `PACKAGE-READY`, `APPROVED`, `PUBLISHED`, `VERIFIED`, `MAINTAINED`.
- **Blocked**: `BLOCKED-PROVENANCE`, `BLOCKED-LICENSE`, `BLOCKED-SECURITY`, `BLOCKED-OWNER-APPROVAL`, `NO-GO-VENDOR-PROTECTED`, `NO-GO-MIXED-PRIVATE-DATA`.

Every blocked state requires one concrete `unblock_event` (source found, written permission, license clarified, secret rotated, scope cut, or approver sign-off).

## Step 0: Owner issue tree (issue-first)

Before capturing intent or inspecting artifacts, find or create three scopes in `internal_owner_repo` (use `manager` if available):

1. **Owner epic**: release scope, audience, source, risk owner, definition of done.
2. **Inventory and review child**: provenance, licenses, companion files, security review, allowlist.
3. **Publish and verify child**: public repo or package creation after approval, fresh-clone smoke, maintenance.

Keep unrelated tracks out of this tree: product smoke goes to runtime owner, CI provisioning to infrastructure owner, launch posts to media owner, commercial terms to sales owner.

## Step 1: Capture release intent

Record in the owner epic without creating the public repo yet:
- intended public repo or registry target
- audience and use case
- source repos, environments, or vendors
- expected file bundles
- intended public license
- approver and post-release maintenance owner

Status after: `DISCOVERED`.

## Step 2: Inventory before copying

Create `release-manifest.yaml` from [references/release-manifest.example.yaml](references/release-manifest.example.yaml). For each candidate record:
- stable artifact ID, source provider/author, exact version/tag/commit
- original license/terms, redistribution basis, modifications
- complete companion-file bundle, exclusions with reasons, current decision
- source locator and internal issue link in internal notes only (never in any public manifest)

Visibility inside an app or runtime does not prove ownership or redistribution rights.

Status after: `INVENTORY` (completed with Step 3).

## Step 3: Classify every file

| Class | Default decision |
|---|---|
| Releaser-authored source | Candidate after license and security review |
| Third-party redistributable source | Candidate with preserved notices |
| Generated build output | Regenerate from allowlisted source |
| Runtime state, cache, queue, session | Exclude |
| Logs, transcripts, histories | Exclude or run separate privacy review |
| Credentials, tokens, cookies, keys | Exclude and rotate if exposed |
| Customer, student, employee, user data | Exclude. Aggregate only under a separate privacy owner |
| Vendor-protected or unknown source | Block |
| Mixed bundle | Split before review |
| Symlink, submodule, archive, binary | Inspect target, content, and license before allowlist |

Every file in the public tree must trace to an explicit allowlist entry.

Status after: `INVENTORY`.

## Step 4: Provenance gate

Prove for each candidate: author, exact version, companion-file origins, modifications, intended public license, and redistribution basis. Unknown origin sets `BLOCKED-PROVENANCE`. Never publish a "cleaned" artifact of unknown origin.

Status after: `PROVENANCE-CLEARED`.

## Step 5: License gate

Verify root and per-file notices, dependency and asset licenses, generated-output terms, trademark limits, copyleft terms, and compatibility with the intended public license. Scan every nested `LICENSE*` file for redistribution bans (`All rights reserved` or vendor-only clauses) and exclude prohibited bundles. Any declared MIT license must include the full verbatim text with the `AS IS` warranty disclaimer.

Attribution is not permission. Missing, custom, or unclear license sets `BLOCKED-LICENSE` until excluded or cleared. Route legal interpretation risks to the owner or counsel.

Status after: `LICENSE-CLEARED`.

## Step 6: Build allowlist and clean package

1. Derive `allowlist.txt` from reviewed manifest decisions.
2. Include complete functional bundles (main file, references, examples, scripts, notices). Orphaning a `SKILL.md` from its references or scripts fails the package.
3. Regenerate generated outputs from allowlisted source where practical.
4. Copy into a fresh staging directory and verify the full file list matches the manifest:

```bash
rm -rf "$STAGING_ROOT/package"
mkdir -p "$STAGING_ROOT/package"
rsync -a --files-from=allowlist.txt SOURCE_ROOT/ "$STAGING_ROOT/package/"
cd "$STAGING_ROOT/package"
find . -type f -print | sort
```

Status after: `LICENSE-CLEARED`.

## Step 7: Security and privacy gate

Exclude at minimum:
- all Step 3 excluded classes (`.env*`, keys, certificates, signing material)
- browser profiles and local storage
- private absolute paths, internal hostnames, private repo or document links, and private repo issue references (`owner/private-repo#N`)
- vendor binaries or assets without redistribution rights
- unreviewed hidden files, archives, or symlink targets

Run checks on the **clean package** from Step 6 (replace `<private_markers>` with pipe-separated values from Setup):

```bash
find . -type l -print
find . -type f -size +10M -print
rg -n --hidden -S '(api[_-]?key|secret|token|password|BEGIN [A-Z ]*PRIVATE KEY|Authorization: Bearer)' .
rg -n --hidden -S '(/Users/|/home/|C:\\Users\\|localhost:[0-9]{2,5}|<private_markers>)' .
git diff --check
```

When installed:

```bash
gitleaks detect --no-git --source .
trufflehog filesystem --no-update .
```

Passing scanners do not replace manual review. Any live secret stops the release: remove, rotate, log internally, rebuild the clean package, and rerun checks.

Status after: `SECURITY-CLEARED` (or `BLOCKED-SECURITY`).

## Step 8: Documentation gate

Clean package must contain: `README.md`, install/use/verification commands, source attribution and notices, public license, security contact, version compatibility, known limitations, maintenance owner and update policy. Claim only compatibility verified by the public smoke test.

Status after: `PACKAGE-READY`.

## Step 9: Release dry run

Complete [references/release-checklist.md](references/release-checklist.md) and present its Dry-run summary plus the proposed outward action (`create repo | change visibility | push | publish package`) to the approver.

Stop and wait for explicit approval. Proceed only for the exact approved target and artifact set.

Status after: `APPROVED` (or `BLOCKED-OWNER-APPROVAL`).

## Step 10: Publish from clean package

After approval:
1. Create or update the public repo or registry package from the clean package only.
2. Preserve public history. Never force-push unrelated work.
3. Include public license and notices.
4. Public repo issue references are allowed in public commits. Never reference private repos (`owner/private-repo#N`), copy private issue bodies or comments, paste local `/Users/...` command output, or leave internal origin comments in public commits, PR bodies, or public issues.
5. Verify visibility, default branch, public URL, and release metadata.

If the target differs from the approved dry run, stop and re-approve.

Status after: `PUBLISHED`.

## Step 11: Verify public boundary

Test as an unauthenticated external user in a fresh temp directory:

```bash
workdir=$(mktemp -d)
git clone --depth 1 https://github.com/OWNER/REPO.git "$workdir/repo"
cd "$workdir/repo"
```

Run documented discovery, install, CLI `--help` or smoke, example/test fixture, and unauthenticated public link checks. Rerun the secret and private-path scans on the fresh clone.

Status after: `VERIFIED` (only after all fresh-clone checks pass).

## Step 12: Record evidence and maintenance

Post the release evidence card in the internal owner issue:

```text
release_status: MAINTAINED
public_url: https://github.com/OWNER/REPO
source_version: ...
manifest: release-manifest.yaml
license_basis: ...
security_checks: ...
publication_commit: ...
fresh_clone_command: ...
fresh_clone_result: PASS
maintenance_owner: ...
next_review: YYYY-MM-DD
```

Record any new failure mode or rule in this skill or its references.

Status after: `MAINTAINED`.

## Final response

Report verified facts only: fields from the Step 12 card (`release_status`, `public_url` or planned target, `security_checks`, `fresh_clone_result` as `PASS | NOT RUN | FAILED`), prepared artifact, public action (`published | not published`), allowed and blocked counts with reasons, internal owner issue reference, and one concrete next gate.
