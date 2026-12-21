# Continuation · cross-component findings and execution evidence

[Batch 5](forensic-batch-5.md) adds regression coverage for NC06 worker inference location and NW02 platform manifest selection. Original observations below remain historical.

[Batch 2](forensic-batch-2.md) adds the NC08 regression for a delayed Settings jobs response. The original interleaving below describes the earlier implementation.

Same baseline cc5de37, Windows Python 3.13.2 and Node 22.17.1. This chapter supersedes the outstanding website, fixture, automation, provenance and support-tool entries of the original inventory. Earlier [architectural traces](forensic-architecture.md) and [matrix](forensic-matrix.md) still apply. Each new item below has no prior severity. All five are CONFIRMED with high confidence in the stated mechanism. Where runtime effects are unobserved they are called out separately.

## NC08 · P2 · Older Settings refresh repaints newer facts

Standalone, all platforms. frontend/app/app.js:5596–5637 loadStatus publishes status, then waits for jobs and optionally worker health before drawing model, update and work panels. At :6064–6067 manual and ten-second refreshes can overlap. The mesh flag limits additional requests but does not serialize rendering. With the first jobs result held back, the actual function rendered revisions 2 then 1 while lastStatus remained 2. The displayed action and latest state can disagree until another refresh. No backend mutation demonstrated. This is independent of NR02's update publication and R45's expanded rows.

frontend/app/test-control-centre.cjs:257–275 awaits successive loads serially. Add deferred responses at every await in both orders, including failure of the newest request. Require coherent state across header and panels, retain a visible stale marker on failure and prevent late results from reinstating removed actions. Use one refresh generation checked before publication, or coalesce pending requests with a final refresh. Avoid starving slower workers. Medium effort with batch 2. Gate reliance on Settings state before accepting the feature. Preserve server-side action validation.

## NR03 · P2 · Invalid release entitlement XML

macOS release signing. desktop/macos/entitlements.plist:3–9 contains a double hyphen inside an XML comment at line 5. desktop/build.py:739,786–790,804–818 passes that file to codesign_file in sign_app before deep verification. Python plistlib rejected the actual input at 5:4. Omitting just those two punctuation characters in memory allowed exactly one true entitlement. This confirms malformed source. Apple tool tolerance and any actual signed package failure remain untested. Argument checks and downstream signature checks cannot prove this input parses on every toolchain.

Small correction in batch 3. Reword the comment only. Parse the checked-in bytes during the offline build tests, assert the exact entitlement map, then compare effective entitlements from the signed app on macOS. Do not add privileges or relax signing to get past the check. Hold the signed macOS lane pending that evidence. Keep separate from R27's evidence binding.

## NT02 · P3 · Native separators break manifest portability

Windows fixture and test infrastructure. fixtures/c07/test_fixtures.py:71–80 compares native string paths with slash keys. fixtures/c07/rehash.py:23–36 files emits the same native strings. The read-only helper produced nine keys with zero overlap with the nine committed keys. A Windows rehash would make a manifest unusable as paths on POSIX. No rehash was written. scripts/test_build_site.py:55–58 uses the same comparison for two assets. This is separate from NT01's archive writer and from checkout byte differences.

Clean committed bytes remove the digest failures and leave the C07 path failure. Site file data and CNAME checks succeeded before the same separator mismatch. Small fix with R16 in batch 0. Canonicalize manifest identifiers and test expectations with relative POSIX paths. Test generation and comparison in both directions on Windows and Linux. Keep hashing exact file bytes and retain nested package markers. Do not rewrite the approved hashes. Blocks portable qualification evidence, no user runtime block.

## NT03 · P3 · Development page contains residual script text

frontend/app/fixture.html:34–120 continues after the external module tag with fragments of the old cases and state builder. HTMLParser recognized an actual image with an event attribute and an additional script at lines 34–35. The same intended input appears as a string in frontend/app/fixture.js:62 and is passed through renderMarkdown at :217–240. The leftover text and extra elements invalidate the isolated visual fixture independently of renderer correctness. This is static first-party sample content. No arbitrary input execution or production impact inferred. desktop/packaging_plan.py:94 classifies both files as development only. desktop/test_packaging.py:61 checks that boundary. No webview run.

All source platforms. Small batch 0 cleanup. Terminate the page after its module and normal closing markup. Parse the fixture DOM before loading the module and assert a single module, empty case container and no sample nodes outside it. Keep the literal renderer case and ensure its output remains text. No standalone release hold if fixture exclusion remains effective.

## NW02 · P3 · Digest tool discards an annotated platform manifest

Optional worker image preparation, all builder platforms. scripts/image-digests.py:49–85 _oci treats every annotated child as an attestation even when it identifies the requested platform. A synthetic nested index with one linux/amd64 image returned 0. Adding only a title annotation to the child descriptor returned 1 with no platform manifest found. Both cases calculated their own descriptor digests. The platform and nested index checks cover the common unannotated case. No false production deployment was observed. docs/worker-operations.md:33 requires independent architecture and integrity evidence.

Small to medium batch 5. Distinguish attestations by their actual type and intended subject, validate the selected image and refuse ambiguous multiple candidates. Preserve the refusal for missing platforms and the Docker archive warning. Add annotated, unannotated, mixed attestation and duplicate-candidate tests before using this reader as a qualification gate. No pre-existing dedicated test module in scripts. No standalone release dependency.

## Source and integration coverage

| Area | Paths, checks and remaining limits |
|---|---|
| Repository controls | .gitattributes, .gitignore, LICENSE, README.md:153–260,299–402, backend/README.md:5–49, frontend/README.md:31–50 and .github/pull_request_template.md establish checkout conventions, distribution notices, developer commands and evidence expectations. .githooks/pre-push:16–66 checks destination refs. scripts/install-hooks.sh:17–38 configures the clone. scripts/setup-branch-protection.sh:54–75,151–284 defaults to the legacy name, checks administrator access and can mutate rules. R65 remains relevant. No hook installation, remote inspection or ruleset change. |
| Build and CI | .github/dependabot.yml:10–23 deliberately omits locks and model inputs. .github/actions/refinix-python/action.yml covers the interpreter and toolkit bindings. refinix-apt/action.yml passes packages to install.sh:4–35 with bounded retries. .github/workflows/package.yml:35–39,96–135,191–203 separates lane selection, hash installation and artifact upload. CI, qualify, release, verify-public and pr-flow-guard were cross-checked against scripts/test_workflows.py:50–374 and R16/65. No hosted runner observations. |
| Distribution | deploy/distribution/README.md:21–58 and workflows/advance-feed.yml:28–94,108–154, refresh-feed.yml:20–77,85–142 and deploy-site.yml:23–55 share beta-feed concurrency. Signing uses temporary material, a prior commit lease, verification and a specific deployment commit. The configured tooling ref and reviewer environments need owner-side evidence. scripts/update_repository.py:127–312,368–530,544–849,869–963,980–1182 separates development publishing, beta roles, staging, anonymous asset checking, advancement, refresh, withdrawal, rotation, verification and bundles. Missing TUF libraries prevent signed round trips here. |
| Release tooling | scripts/qualification_record.py:112–170 requires a complete check set and matching package record. release_assemble.py checks agreement between packages and reports. verify_public.py checks downloads separately. Cross-read qualify_macos.py, qualify_windows.py, qualify_package_launch.py, qualify_update_journey.py and qualify_deb.py for launch status, scratch roots, prior version, interruption, rollback and package identity. See R12, R22, R27 and [release](forensic-release.md). Fake bytes and simulated checks do not validate a native update. |
| Runtime measurement | scripts/engine_parity.py:346–358,396–445,470–490 samples connections, starts a separate baseline and marks evidence unaccepted. od03_runtime_comparison.py:63–64,113–272,420–422 parses stream timing and response hashes. measure_performance.py:46–112,132–204,258 manages child lifetime and synthetic measurements. qualify_execution.py and qualify_sandbox.py distinguish representative tasks from enforcement. qualify-ocr-worker.ps1:7–39 inspects host and runtime. Only parsers, simulated task checks and source syntax exercised. No device probes or benchmark claims. |
| Evidence | Four qualification-artifacts/macos records with artifact_version loaded via backend.contracts.qualification.read. Workflow counts were 3, 1, 1 and 3, all reporting passed and release_accepted false. The parity JSON is a distinct measurement format, also false. docs/plans/lan-peer-compute-spec.md:6–70 proposes discovery, two-sided approval and receiver controls. docs/workflow-diagram.html is explanatory. Neither constitutes implementation or current device evidence. |
| Fixtures | fixtures/c07/make_scan.py, provenance.json, rehash.py, code/expected.json, pumpcheck source and tests, documents/expected.json, report, SOP and scan are covered by test_fixtures.py:61–371. Synthetic provenance, image structure and regeneration, cited clauses, absent values, deliberately failing baseline and repair on a copy were exercised. The intentionally broken pumpcheck example is tested by its enclosing suite. |
| UI | frontend/app/app.js:151–442 replay, :475–1189 context and model choices, :1190–1963 chat, :2004–2960 Code, :2961–4177 runtime and hub, :4178–4927 updates and peers, :4928–5595 proof and charts, :5596–6069 refresh and wiring, :6080–6556 explorer and conversation restoration. markdown.js:28–98,135–333 constructs inline, list and table nodes. index.html, code.html and control.html root-relative paths resolve under frontend/app. control.html:134,195 supplies setup and updates fragments. app.css, overrides.css and refinix.css received structural and targeted focus/motion checks. Eight Node suites use simulated DOM. |
| Design and export | frontend/design/README.md and assets/README.md explain design assets. Chat, Code, Control, Documents, pairing and both onboarding pages are prototypes. shell.js:48–114 scopes panel preferences and keyboard dismissal. Their font references are outside the shipped app. site.html:734–1280 and docs.html:738–815 handle navigation, media and theme. The 13 CSS files across both trees parsed without top-level errors. scripts/build-site.sh:127–181 permits two missing lockup images with SVG fallbacks. Real-source temporary export produced two pages, two stylesheets and 13 byte-identical assets. scripts/build-brand-assets.py:34–47,79–134 uses checked-in masters and generates packaged art. Local image structure checked without rewriting. Video decoding, actual layout and accessibility remain unobserved. |

## Offline outcomes for this chapter

Count unittest methods once per selected run. A method with seven failing subtests is one failed method. The first combined scripts session lost its terminal result during interruption. Only the complete rerun is credited. Do not sum retries or this continuation with the earlier 686 executions.

| Run | Passed | Failed methods | Errors | Notes |
|---|---:|---:|---:|---|
| Node |248|0|0|Eight suites, zero skipped |
| Six scripts modules |68|1|1|70 ran. Four failing subtests in test_temporary_signing_keys_are_private_and_removed_on_exit under Windows Bash. test_ubuntu_exposes_only_its_toolkit_bindings hit WinError 1314 creating a temporary symlink. No native signing conclusion. |
| C07 checkout |30|2|0|32 ran. Seven digest subtests plus one separator assertion. |
| C07 committed bytes, separate diagnostic |31|1|0|Same 32 methods, only separator failure. |
| Site exporter Python body, adapted |9|1|0|Shell launcher replaced by direct stdin execution of its embedded Python. NT02. |
| Launcher and APT tests, adapted |4|0|0|Three launcher methods and one retry method with five subcases. Shell functions substituted for POSIX command stubs. No services, installer or network. |

Git Bash initially failed to initialize with 0xC0000022. Negative cases from that attempt carry no credit. A permitted retry with fake commands exercised the launcher and retry paths. Bash syntax checks on LF inputs returned zero for eight scripts and two initial startup failures. Retrying pre-push and setup-branch-protection.sh under set -n returned zero. Bash parsing is only a partial check for the zsh setup script. The PowerShell parser reported zero errors. Of 23 JS units the initial stdin check used the wrong CommonJS mode for three ES modules. All three passed again with module mode. No real webview.

## Reproducible commands

The [companion transcript](forensic-transcript.md) contains the complete source scans, corrected adapters and probes. Commands ran at checkout root. Temporary copies were disposable. The site-only adapter ran in a separate session.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONUTF8='1'
python -B -m unittest discover -s fixtures/c07 -p test_fixtures.py
$env:PYTHONDONTWRITEBYTECODE='1';$env:PYTHONUTF8='1';$env:PATH="C:\Program Files\Git\usr\bin;$env:PATH";python -B -m unittest scripts.test_od03_parser scripts.test_qualify_execution scripts.test_qualify_sandbox scripts.test_release_assemble scripts.test_verify_public scripts.test_workflows 2>&1 | ForEach-Object { "$_" } | Select-String 'FAIL|ERROR|Ran |^OK|Error:|Exception:|skipped';node --test "frontend/app/*.cjs" | Select-Object -Last 10
```
