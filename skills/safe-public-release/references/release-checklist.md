# Safe Public Release Checklist

Use for the Step 9 dry run. Mark only checks that actually ran or were manually verified.

## Owner issue tree and intent

- [ ] Internal owner epic exists before extraction.
- [ ] Inventory/review and publish/verify children are split.
- [ ] Public artifact, audience, and exact public target are named.
- [ ] Approver and maintenance owner are named.

## Inventory and provenance

- [ ] `release-manifest.yaml` exists with stable artifact IDs, source owner, and exact version/tag/commit.
- [ ] Complete companion-file bundle is listed.
- [ ] Runtime state, generated files, logs, user data, symlinks, submodules, archives, and binaries are classified and inspected.
- [ ] Releaser modifications are recorded.
- [ ] Unknown-source files are excluded or blocked.
- [ ] Public manifest contains no private paths, internal URLs, or private repo issue references.

## Licensing

- [ ] Root, per-file, dependency, asset, and generated-output terms are checked.
- [ ] Intended public license is compatible with every allowlisted file.
- [ ] Required attribution and notices are preserved.
- [ ] Missing, custom, or unclear licenses are excluded or blocked.

## Allowlist and clean package

- [ ] `allowlist.txt` comes from reviewed manifest decisions.
- [ ] Clean package was built into a new directory without copying a whole private or runtime tree.
- [ ] Main files include all companion references, examples, scripts, and notices.
- [ ] Generated outputs were regenerated from allowlisted source where practical.
- [ ] Clean package file list matches `allowlist.txt` and manifest.

## Security and privacy

- [ ] `.env*`, credentials, tokens, cookies, keys, and signing material are excluded.
- [ ] Logs, caches, queues, sessions, histories, and user/customer/student/employee data are excluded.
- [ ] Private paths, hostnames, private links, and private repo issue references (`owner/private-repo#N`) are removed.
- [ ] Hidden files, large files (`>10M`), and symlink targets were reviewed.
- [ ] Secret-pattern scan, private-path scan, and `git diff --check` ran on the clean package.
- [ ] `gitleaks` and `trufflehog` results recorded, or unavailability noted with `BLOCKED-SECURITY`.
- [ ] Any live secret found was removed, rotated, and rescanned.

## Public documentation

- [ ] `README.md` covers purpose, audience, install/use, verification smoke, compatibility, known limitations, and maintenance policy.
- [ ] Public license, attribution/notices, and security contact are present.

## Approval dry run

- [ ] Dry-run summary shown to approver with exact target, allowed/blocked lists and counts, license basis, actual check results, fresh-clone plan, and open risks.
- [ ] Explicit approval received for this exact target and artifact set.

## Publication and fresh verification

- [ ] Public repo or registry package published from the clean package with verified visibility and default branch.
- [ ] Public commits reference public repo issues only. No private repo references (`owner/private-repo#N`) or private issue content appear in the public artifact.
- [ ] Fresh temp clone passed without private auth: install/discovery, smoke test, link check, secret scan, and private-path scan.
- [ ] Status moved from `PUBLISHED` to `VERIFIED` only after fresh clone passed.

## Maintenance

- [ ] Maintenance owner accepted ownership with next review date and update policy.
- [ ] Blocked and excluded candidates remain documented internally.
- [ ] New failure modes added to the skill or references.

## Dry-run summary

```text
Release:
Target:
Outward action:
Current status:
Allowed artifacts:
Blocked/excluded artifacts:
License basis:
Security/privacy checks run:
Fresh-clone plan/result:
Maintenance owner:
Open risks:
Approval:
Next gate:
```
