---
name: safe-public-release
description: >-
  Allowlist-first pipeline to sanitize and publish code, skills, prompts, templates,
  fixtures, or workshop assets from private/mixed repos to a public repo or registry:
  provenance inventory, license/security gates, clean staging package, approval dry run,
  and fresh public-clone smoke. Triggers: "open source this", "publish these skills",
  "make this repo public", "export and sanitize", "подготовь публичный релиз",
  "выложи скиллы", "опенсорсни", "санитизируй и опубликуй". Not for upstream bugfix PRs,
  vulnerability disclosure, or creating private corp-* departments (use corp-doctor).
---

# Safe Public Release

Turn private, vendor, runtime, or mixed artifacts into a public package without leaking secrets, private state, or unredistributable material. **Allowlist-first:** never copy a whole private directory and rely on denylist cleanup.
**Output language:** match user's language (natural Russian or English, never caveman prose).

Pipeline: `intent → owner issue tree → inventory → provenance → license → security/privacy → allowlist → clean package → approval → publish → fresh public verification → maintenance`

## Hard Safety Boundary
Before creating a public repo, changing visibility, pushing a release, or publishing a package:
1. Complete inventory + `release-manifest.yaml`.
2. Reach `PACKAGE-READY` with 0 provenance/license/security blockers.
3. Show user the dry run (Step 9).
4. Receive explicit approval for the exact public target and artifact set.
"Prepare" or "review" authorizes read-only analysis and internal artifacts only, never public mutation.

## Out of Scope
- Upstream bugfix PR → repo PR workflow.
- Security vulnerability disclosure → vendor private channel.
- Tool evaluation → product/runtime owner (evaluation ≠ redistribution rights).
- Creating private `corp-*` department → `corp-doctor`.
- Routine edit to already-public, owner-authored, clearly licensed repo → normal workflow.

## Config (User → Project Rules → Defaults)
`internal_owner_repo`, `public_github_owner`, `staging_root: /tmp/safe-public-release`, `allowed_public_licenses: MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause`, `secret_scanners: gitleaks, trufflehog`, `approval_mode: explicit-before-publish`.
Missing optional scanner does not block preparation; log gap and complete manual + repo-native checks before unblocking. Never claim an unrun scan passed.

## Owner Issue Tree & Status Model
In internal owner repo (use `manager` if present), maintain 3 scopes: (1) Owner epic (goal, audience, risk owner, DoD); (2) Inventory/review child; (3) Publish/verify child. Keep unrelated smoke/CI/launch/sales in their own owners.
- **Progress (exact 1):** `DISCOVERED`, `INVENTORY`, `PROVENANCE-CLEARED`, `LICENSE-CLEARED`, `SECURITY-CLEARED`, `PACKAGE-READY`, `APPROVED`, `PUBLISHED`, `VERIFIED`, `MAINTAINED`.
- **Blocks (each requires 1 `unblock_event`):** `BLOCKED-PROVENANCE`, `BLOCKED-LICENSE`, `BLOCKED-SECURITY`, `BLOCKED-OWNER-APPROVAL`, `NO-GO-VENDOR-PROTECTED`, `NO-GO-MIXED-PRIVATE-DATA`.

## Steps 1–12
1. **Intent:** record target repo/artifact, audience, sources, expected bundles, license, approval owner, maintenance owner. Do not create public repo.
2. **Inventory:** build `release-manifest.yaml` from [references/release-manifest.example.yaml](references/release-manifest.example.yaml) (artifact ID, source owner/version, internal-only source locator, original license, redistribution basis, modifications, full companion bundle, exclusions, decision). Visibility inside a runtime/app ≠ redistribution permission.
3. **Classify every file:**
   - Owner-authored source → candidate after license/security review.
   - Redistributable third-party → candidate preserving notices.
   - Generated build → regenerate from allowlisted source.
   - Runtime state/cache/queue/session, logs/transcripts, customer/student/user data → exclude.
   - Credentials/tokens/cookies/keys → exclude; rotate immediately if exposed.
   - Vendor-protected/unknown source → block; mixed bundle → split first; symlink/submodule/archive/binary → inspect target + license first.
4. **Provenance gate:** prove author/owner, exact version, companion origin, edits, target license, redistribution basis. Unknown → `BLOCKED-PROVENANCE` (never publish unexplained "cleaned" files).
5. **License gate:** verify root/per-file/dependency/asset licenses, generated-output terms, trademarks, copyleft, compatibility. Attribution ≠ permission; unclear → `BLOCKED-LICENSE`. Not legal advice; route material risk to owner/counsel.
6. **Security & privacy gate:** exclude `.env*`, keys, OAuth/cookies, certs, logs/caches/sessions, browser profiles, PII, private paths/hostnames/links, confidential internal issue IDs, unreviewed symlinks/archives/hidden files. Run on **clean staging tree**:
   ```bash
   find . -type l -print
   find . -type f -size +10M -print
   rg -n --hidden -S '(api[_-]?key|secret|token|password|BEGIN [A-Z ]*PRIVATE KEY|Authorization: Bearer)' .
   rg -n --hidden -S '(/Users/|/home/|C:\\Users\\|private-|corp-|localhost:[0-9]{2,5})' .
   git diff --check
   ```
   Run `gitleaks detect --no-git --source .` and `trufflehog filesystem --no-update .` if installed. Live secret → stop, remove, rotate, log internally, rerun.
7. **Allowlist & clean staging:** derive `allowlist.txt` from manifest keeping whole functional bundles (`SKILL.md` + `references/` + `scripts/` + notices — orphaned main file = fail), stage via `rsync -a --files-from=allowlist.txt SOURCE_ROOT/ "$STAGING_ROOT/package/"`, verify staged file list matches manifest.
8. **Docs gate:** include `README.md`, install/use/verify commands, attribution/notices, license, `SECURITY.md`, compatibility/version (only what smoke verified), known limits, maintenance owner.
9. **Release dry run:** use [references/release-checklist.md](references/release-checklist.md). Show release name, target, allowed count/list, blocked/excluded count+reasons, source licenses, checks actually run + results, fresh-clone plan, maintenance owner, open risks, proposed outward action. **STOP** and wait for explicit approval.
10. **Publish:** only for approved target/set; push from staging tree preserving history (never force-push unrelated work); include license/notices; trailer `refs owner/repo#N` if appropriate; never copy private issue bodies/comments. Target changed → stop and re-approve.
11. **Fresh public-boundary smoke:** `workdir=$(mktemp -d) && git clone --depth 1 https://github.com/OWNER/REPO.git "$workdir/repo"`. Run documented discovery/install/CLI/smoke/unauthenticated access checks + repeat secret/private-path scans. `PUBLISHED` → `VERIFIED` only after PASS.
12. **Evidence & maintenance:** post card in internal owner issue (`release_status: VERIFIED`, `public_url`, `source_version`, `manifest`, `license_basis`, `security_checks`, `publication_commit`, `fresh_clone_command/result`, `maintenance_owner`, `next_review`). Fold new failure modes back into this skill.

## Final Response (Verified Facts Only)
Report: `Prepared`, `Status`, `Public action (published | not published)`, `Target`, `Allowed`, `Blocked/excluded`, `Checks run`, `Fresh public verification (PASS | NOT RUN | FAILED)`, `Owner issue`, `Next gate`.
