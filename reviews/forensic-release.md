# Release and desktop audit at cc5de37

[Batch 6](forensic-batch-6.md) strengthens native report validation, package assembly and update journey evidence. The current recommendation is to hold all three release lanes pending native qualification.

[Batch 3](forensic-batch-3.md) records the later source changes, offline regressions, deferred pairing work and native recovery gates. This chapter retains the original findings.

This batch covers 22 prior records and two independent findings. Evidence is static except where noted. Paths in the table use C = backend/coordinator/, D = desktop/, S = scripts/, W = .github/workflows/, F = frontend/app/. All means Windows, Ubuntu and macOS. Gate denotes a proposed blocker for that lane, not a claim about any published build. Other items should be scheduled in their stated scope. Risk and effort are small (S), medium (M) or large (L) together unless differentiated. Confidence is high for the cited control flow. The interpretation notes qualify native behavior, reachability and counterevidence. Last column includes a required future binary test after the arrow.

| ID | Original | Reassessed | Disposition | Evidence | Exposure | Action | Verification |
|---|---|---|---|---|---|---|---|
| R12 | P1 | P1 | CONFIRMED | S/verify_public.py:53–65,79–110 check → download trusts supplied file names and writes before verification even on site mismatch | All, public verifier, gate | M confine fresh outputs, fail early | Source → rejected paths and linked targets leave existing files intact |
| R13 | P2 | P2 | CONFIRMED | S/verify_public.py:98–125 check counts a stray-link assertion as sufficient work without files | All, public gate | S require expected lanes and successful first installs | Reproduced → zero available lanes must fail |
| R14 | P2 | P2 | CONFIRMED | C/credentials.py:148–156 Keychain.store passes reversible bytes to a CLI despite OS protection at rest | macOS pairing, gate before mesh | M native store and R75 read contract | Source → synthetic secret and encodings absent from process arguments |
| R16 | P2 | P2 | CONFIRMED | W/ci.yml:45,67–72 discovers only dependency pins in desktop, W/qualify.yml:115–119,185 selects some more | All, CI gate | S enumerate offline desktop suites and justify skips | Source → test inventory minus scheduled and explicitly native suites is empty |
| R22 | P2 | P1 | CONFIRMED | D/deb_root.py:524,737,952–988,1004–1027 recover and rollback can persist blocked yet refuse it on retry, D/update_apply.py:543 rejects launch | Ubuntu, failed repair, gate | L authorised reconciliation of both records | Source → repaired triggers allow bound retry and wrong owner remains refused |
| R27 | P2 | P1 | CONFIRMED | S/qualify_macos.py:124–168,189–217 main merges earlier checks then hashes current files, floor only launches DMG app | macOS, release evidence gate | M bind partial report before reuse | Source → same version with changed ZIP fails merge |
| R28 | P2 | P2 | CONFIRMED | S/update_repository.py:869–910 withdraw edits current pointer selectively, C/updates.py:899–906,928–953 reads inherited schema and OS | All, withdrawal gate | M restore original compatibility metadata from retained verified evidence | Source → eligible older client sees restored build, newer client refuses downgrade |
| R29 | P2 | P1 | CONFIRMED | D/build.py:771–781,1431–1436 check_release_checkout ignores untracked files, D/packaging_plan.py:230–247 frontend_data_files walks disk | All, reused public build tree, gate | M enforce commit membership and bytes for shipped inputs | Source → extra local frontend JSON cannot enter public output |
| R30 | P2 | P3 | CONFIRMED | D/build.py:180–223,540–574,1443–1467 main rejects recorded number before find_reuse | All, retained builds | M separate identity reuse from new number admission | Source → emitted matching record reuses intact bytes and never rebuilds same number |
| R43 | P2 | P2 | CONFIRMED | F/app.js:4222–4237,4272–4288,4504 verified state masks newer offer despite C/updates.py:1086–1117 start_download matching version and target | All, staged update | M compare offer identity consistently | Source → verified V2 plus V3 offer enables one V3 action |
| R44 | P2 | P2 | CONFIRMED | C/install_methods.py:370–381 DebPackage.prepare returns recovery_copy, C/updates.py:755–766 _kept exposes previous_package, F/app.js:4344–4347 requires previous_app | Ubuntu, committed update | S render package and data separately with availability | Source → retained deb shown and missing copy flagged |
| R65 | P2 | P2 | CONFIRMED | W/pr-flow-guard.yml:25–33 Enforce branch flow compares head name only | All, shared PR process | S require matching repository identity | Source → only same-repository dev passes for main |
| R68 | P2 | P2 | CONFIRMED | S/release_assemble.py:336–339 emits minimum_os, S/verify_public.py:98–120 check searches warning and URL without minimum | All, public gate | M verify each first-install card individually | Source → omit or swap just one card's minimum and fail |
| R69 | P2 | P1 | CONFIRMED | D/update_apply.py:322–332,475–489,565–591 hand_off trusts existing helper directory after partial clone, on_launch exhausts retries | All, interrupted update, gate | M publish validated clone atomically | Source → interrupted copy then healthy retry launches complete helper |
| R74 | P1 | — | FALSE POSITIVE | C/credentials.py:211–225,285–304 CredentialManager.store assigns a typed pointer to a ctypes structure which retains ownership on tested CPython | Windows pairing, no demonstrated corruption | S retain lifetime test | Forced GC observed live object → repeat on packaged interpreter |
| R75 | P2 | P3 | CONFIRMED | C/credentials.py:158–170 Keychain.load guesses hex for ambiguous legacy plaintext, backend/worker/pairing.py:46,214 mints odd-length tokens | macOS legacy or custom pairing only | M handle explicit versions with R14 | Mock altered plaintext → preserve literal 4142 and documented legacy representations |
| R76 | P2 | P2 | CONFIRMED | S/verify_public.py:39–66,91–93 download checks final URL after opening destination, check splits sums on whitespace | All, verifier gate with R12 | M validate each hop and checksum grammar | Source → refuse transport downgrade before I/O, reject malformed records cleanly |
| R83 | P2 | P2 | CONFIRMED | D/update_windows.py:215–231,265–281,305–326 wait_for leaks process handle on timeout, registry_restore ignores delete failure | Windows recovery, registry gate | M single cleanup owner and compare restored values | Timeout mock → close once on all exits and reject incomplete restore |
| R84 | P2 | P2 | CONFIRMED | C/recovery.py:100,133,301 and C/provisioning.py:127,175 direct replace, C/install_methods.py:204 WindowsSetup.location uses access hint | Windows, lock contention, medium native confidence | M bounded transient retry, validate actual write at prepare | Source → transient sharing failure succeeds, permanent denial stops |
| R86 | P2 | P2 | CONFIRMED | C/install_methods.py:152–168,215–227,301–304,358–380 only MacApp.prepare budgets space before writes | Windows and Ubuntu preparation | M budget per volume, durable copy and cleanup | Source → insufficient space means typed disk refusal and no copies |
| R87 | P2 | P2 | CONFIRMED | D/build.py:180–184,1011,1443–1444 sign_windows_files preserves shell quotes, main scans fixed output tree | Optional Windows signing and all custom output builds | M parse argv unambiguously and make record root explicit | Parser reproduced → exact arguments and custom history enforced |
| R90 | P2 | P3 | CONFIRMED | D/shell.py:964–979,1030 _stop_on_sigterm returns without closing pipes on setup failure | Windows expected, all on error, medium native confidence | S platform-aware setup and unwind | Source → reject wakeup FD and observe both closed |

## Release decisions and coupled regression design

**Public verification (R12, R13, R68, R76).** W/verify-public.yml:42,106–118 invokes the script with expected version, then the native stage separately needs actual files. An empty verifier success does not imply successful installation. S/test_verify_public.py:150 checks an older version with no lanes, so the version mismatch conceals R13. The verifier's original temporary directory uses mkdtemp without cleanup. Keep the operator's explicit output separate from scratch storage. Before fetching assets, require matching expected identity, a lane and format inventory appropriate to this release class, unique plain portable names, exact sizes, consistent sums and card-specific labels. Validate HTTPS and approved hosts on each redirect, including metadata. Use private fresh staging, exclusive temporary files, bounded streaming and atomic publication only after verified completion. Refuse existing unsafe destinations and clean failed intermediates. Test truncation, duplicate sums, moved warning, interrupted streams and absence of leftover files. The current producer S/release_assemble.py:357 emits two spaces, so binary marker compatibility is secondary. Trusting the same website for hashes and files checks consistency only. The installed signed channel is separate.

**Build identity (R16, R27–30, R65, R87).** W/release.yml:288–297 normally reuses one artifact, lowering the chance of a manual mix. S/qualification_record.py:90–122,143–168 and S/release_assemble.py:302–322 cannot reconstruct which ZIP earlier checks used once rehashed. Compare package set, digests, lane, source and embedded identity before inheriting checks. Preserve stage-specific host evidence. S/test_verify_public.py:162 mocks requested versions. C/test_updates_beta.py:454 covers withdrawal without changing compatibility. Retain authenticated historical pointer fields and reject a missing history rather than guessing. D/test_build.py:177–224 tests retained hashes in isolation, :557,623 checkout checks, :604 signing configuration. A clean hosted tree lowers R29 likelihood but snapshot hashes describe actual contents without proving their origin. Keep scratch builds flexible. Handle R30 and the record-root half of R87 together, explicitly binding reuse to requested public number too. Use a structured argument array for signing with backwards compatibility tests for quoted paths. Beta unsigned policy lowers signing urgency. PR name checks alone establish neither merge permissions nor repository settings. D/test_review_fixes.py:20–308 includes startup, lock, disposal, reused coordinator and renderer tests. Qualification runs that suite, yet lifecycle, update_apply, packaging and install_flow are missing from listed gates. Keep native opt-ins separate and publish skip reasons.

**Credential handling (R14, R74, R75).** C/test_credentials.py:93–126 checks literal plaintext and simulated hex output. The runner contract cannot establish actual Keychain representation. Current token_urlsafe(32) yields 43 characters, preventing successful even-length hex decoding of normal plaintext. Nonhex text also falls back unchanged. R75 concerns allowed plaintext and legacy compatibility, not routine loss. Preserve service/account keys and raw bytes, use a versioned format for new records, retain ambiguous originals and verify readback before any replacement. Avoid guessing from character shape. Native round trips require disposable stores on each platform. The Windows probe below tests the exact alleged ownership gap using the portable structure in C/test_credentials.py:199–295. An explicit local variable could improve readability. No current memory lifetime failure was established.

**Update journey (R22, R43–44, R69, R83–86, R90).** User check or offline import → UpdateService._decide → staged package and evidence → admit_staged checks newer version, lane, maturity, format and compatibility → _prepare → ready → D/shell.py:733–835 quiescence and handoff → helper under workspace lock → OS replacement → supervised relaunch → UI ready and commit or rollback. C/updates.py:1372–1479 rechecks evidence and removes failed working directories. R86 concerns avoidable partial copies and generic failure, not guaranteed corruption. Account for retained recovery bytes separately, retain the last verified copy and still handle mid-copy exhaustion. R84 needs short Windows-specific retry only for transient errors, with the journal remaining recoverable. Avoid write probes during status polling. D/update_apply.py:121–139 already retries journal replacement. F/test-update-control.cjs:110–118 separates verified and offered states. Preserve explicit cancellation of previously prepared work and recheck backend identity before any install.

D/update_apply.py:751–771,997–1028,1047–1084 swaps the Mac app and retains the previous tree, sets Windows aside before contained setup, and relies on privileged Debian package evidence for rollback. No directory swap is expected on Ubuntu. D/test_update_methods.py:188–257,278–348 simulates commit, crash and failed rollback. D/test_deb_root.py:325–344 does not demonstrate re-entry from blocked. Never clear a blocked journal solely on relaunch. Maintain owner, attempt, package and data binding. Require native kill-point testing before and after each swap, rollback, restart and database restore. A helper executable alone cannot establish clone completeness. Preserve an active helper and avoid retrying damaged sources.

R83's environment allegation is weaker. D/shell.py:772–773 selects carried variables and D/update_apply.py:334–348 already filters helper spawn before reapplying them. Windows relaunch merges again, but ordinary inheritance of the intended data root is required. No unintended propagation demonstrated. Test deliberate omission and retained roots separately. Close the installer handle even on record callback failure, without double-closing it or losing job containment. Reject unexpected registry state instead of recursively deleting unrecorded subkeys. R90's exact failure point depends on Windows Python. Restore prior wakeup configuration before closing registered descriptors and verify shutdown on Unix too. This is a bounded per-launch leak, not measured ongoing growth.

## Independent findings

**NR01 — Failed Windows registry reads become authoritative absence.** P2 CONFIRMED, high logic confidence, Windows standalone rollback gate, M, related to R83. D/update_windows.py:242–280 registry_snapshot catches any open error as missing and any enumeration error as end. D/update_apply.py:1058–1059 saves that result before setup and :1023 restores it on failure. If a transient read fails and subsequent access succeeds, rollback can delete a formerly present uninstall entry or restore only some values even when DeleteKey succeeds. Limited to this install's registration, repair may require reinstall. D/test_update_methods.py:85–89 substitutes a complete dictionary. Distinguish missing and end-of-enumeration from all other failures and stop before moving the app if a snapshot is incomplete. Preserve intentional absence. Inject denied open and mid-enumeration errors and require zero mutation, then verify exact native rollback on disposable Windows. Mock below observes the delete request only.

**NR02 — Update check publishes stale state after yielding exclusivity.** P2 CONFIRMED, high confidence, all standalone platforms, uncommon overlapping requests, M, paired with R43. C/server.py:4601–4610,4780 uses threaded requests. C/updates.py:796–846 UpdateService.check releases _busy before storing offer and last_check under separate lock acquisitions. Another completed check can be overwritten by the earlier result. import_bundle:1327–1333 has similar ordering, untested. Settings can advertise stale state until rechecked. This does not establish bypass of install validation. C/test_updates.py:97 tests metadata fetching. Commit offer and status atomically before release, avoid re-entering the nonrecursive lock from _record_check, then use a barrier to require the second completed result to remain current. Also check failure and import ordering. Resolve before concurrent update UI acceptance.

## Verification ledger

Windows PowerShell in repo root, Python 3.13.2, no live service, installer or real credential call. First command ran 12 passing, zero failed or skipped. The next three are observation scripts, all exited normally. One earlier combined shell submission failed parsing before Python ran. Observed live buffer, false literal roundtrip, empty verifier pass, preserved quote characters, zero closes on timeout, absent snapshot with one deletion request, then B completed but A published last. No device or package qualification. Source review was focused on paths named here. Full native bindings, installer scripts, dependency manifests, external settings, root operations, all workflow jobs, native shell lifecycle and off-device release artifacts remain outside complete coverage. Repeat with packaged interpreters, scratch application data and exact immutable packages on all three native lanes under separate approval.

```powershell
python -B -m unittest backend.coordinator.test_credentials.CredentialManagerBackend
@'
import ctypes, gc, weakref, json, shlex
from unittest.mock import patch
from backend.coordinator import credentials as c, test_credentials as t
from scripts import verify_public as v
from pathlib import Path
from tempfile import TemporaryDirectory
class Observer(t.FakeAdvapi):
    def CredWriteW(self, ref, flags):
        gc.collect()
        assert seen[0]() is not None
        print("buffer live", bool(ref._obj._objects))
        return super().CredWriteW(ref, flags)
seen=[]
create=ctypes.create_string_buffer
def watch(*args):
    obj=create(*args)
    seen.append(weakref.ref(obj))
    return obj
with patch.object(ctypes,"create_string_buffer",watch):
    c.CredentialManager((ctypes,Observer(),t.CREDENTIAL)).store("fixture","sample")
print("roundtrip",c.Keychain(t.Recorder(stdout="4142")).load("fixture")=="4142")
with TemporaryDirectory() as d, patch.object(v,"fetch",side_effect=[(b"", ""), (json.dumps(dict(lanes={},checksums="stub")).encode(),""),(b"","")]):
    print("empty",v.check("https://example.invalid",None,Path(d))["passed"])
print(shlex.split('tool /n "Example Name" "{file}"',posix=False))
'@ | python -B -
@'
from desktop import update_windows as w
from unittest.mock import Mock
k=Mock()
k.WaitForSingleObject.return_value=w.WAIT_TIMEOUT
assert w.wait_for(Mock(api={"k":k}),{"handle":1},0) is None
print("process closes", k.CloseHandle.call_count)
reg=Mock()
reg.OpenKey.side_effect=PermissionError()
snapshot=w.registry_snapshot(reg)
w.registry_restore(snapshot,reg)
print("snapshot",snapshot,"deletions",reg.DeleteKey.call_count)
'@ | python -B -
@'
import threading
from backend.coordinator.updates import UpdateService
s=object.__new__(UpdateService)
s.feed=True
s.last_check=None
s.unavailable_reason=lambda:None
s._lock=threading.Lock()
s._online=lambda:(None,None)
offers=iter([{"version":"A"},{"version":"B"}])
s._decide=lambda x:next(offers)
s.describe=lambda:s.offer["version"]
class Gate:
    lock=threading.Lock()
    acquire=lock.acquire
    first=True
    def release(self):
        self.lock.release()
        if self.first:
            self.first=False
            print("second completed",s.check())
s._busy=Gate()
print("final",s.check(),s.last_check["detail"])
'@ | python -B -
```
