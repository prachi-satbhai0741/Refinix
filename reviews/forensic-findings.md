# Independent findings and follow-up experiments

[Batch 6](forensic-batch-6.md#continuation-gates) revisits NT01–05, NC08, NR03–04 and NW02. Windows offline evidence and outstanding POSIX, native signing and device checks are recorded separately.

[Batch 5](forensic-batch-5.md) covers NW01 lease ownership, NW02 annotated OCI manifests and NC06 worker Proof Card provenance. The original reproductions below describe the baseline.

[Batch 4](forensic-batch-4.md) records the NM01 commit and cancellation boundary and NM02 queue handoff fixes. [PR #103](forensic-batch-4.md#pr-103-defensive-fixes) extends NM02 coverage to failed thread starts, same-model retry and continued queue processing after a failed launch.

[Batch 3](forensic-batch-3.md) records NR01–04 changes and the remaining host checks for registry recovery, signed entitlements and a fresh macOS setup.

[Batch 2](forensic-batch-2.md) records the NC02, NC04, NC07 and NC08 fixes and verification, including the 50 and 500 turn query comparison.

[Batch 1](forensic-batch-1.md) records the local NC01, NC03 and NC05 corrections, fault-injection results and remaining verification. The original reproductions below are preserved.

The table records discoveries at cc5de37. [Batch 0](forensic-batch-0.md) corrected NT01–05 locally. Its results supersede the earlier fixture, Windows cleanup and separator outcomes. Both byte checks failed in the original workspace and passed in the [clean LF checkout](forensic-batch-0.md#clean-lf-verification) at ff9408f.

The independent register contains 21 confirmed findings at the stated evidence levels. One P1 concerns deferred execution. Fourteen P2 and six P3 findings affect the lanes identified below. These are new IDs without historical severities. See the linked narratives for exposure, limits, regression design and release implications.

| ID | Severity | Mechanism | Evidence and decision |
|---|---|---|---|
| NC01 | P2 | Reply launch failure strands created job | [Core](forensic-core.md#independent-findings) · fail admission coherently |
| NC02 | P2 | Prompt drops an input still credited in draft | [Core](forensic-core.md#independent-findings) · gate source attribution |
| NC03 | P2 | Apply audit emits applied before decision | [Core](forensic-core.md#independent-findings) · gate affirmative write evidence |
| NM01 | P2 | Cancelled operation can finish installation | [Models](forensic-models.md#independent-findings) · gate managed install |
| NM02 | P2 | Worker exit strands queued provisioning | [Models](forensic-models.md#independent-findings) · gate queue |
| NR01 | P2 | Windows rollback treats unreadable registry state as absent | [Release](forensic-release.md#independent-findings) · gate Windows |
| NR02 | P2 | Older update check can publish last | [Release](forensic-release.md#independent-findings) · gate overlapping checks |
| NW01 | P1 | Former lease holder publishes terminal cancellation | [Workers](forensic-workers.md#nw01--a-former-owner-can-publish-terminal-cancellation) · gate mesh |
| NC04 | P2 | Silent truncation inside a worksheet cell | Synthetic ZIP below |
| NC05 | P2 | Failed deletion can leave attachment rows pointing to missing files | Temporary SQLite fault below |
| NC06 | P2 | Worker proof labels execution local in Pod explanation | Synthetic attempt below |
| NC07 | P3 | Full history reissues three source queries per submitted turn | SQL trace below |
| NT01 | P3 | Windows ZIP fixture changes the name under test | [Test and diagnostic](forensic-coverage.md#archive-test) |
| NC08 | P2 | Older Settings response replaces newer panels | [Controlled interleaving](forensic-crosscheck.md) |
| NR03 | P2 | Invalid XML in macOS release signing input | [Parser evidence](forensic-crosscheck.md) |
| NR04 | P2 | Local macOS build omits runtime dependencies | [Lock comparison](forensic-release-followup.md) |
| NT02 | P3 | Windows path separators break manifest comparisons | [Committed-byte and export checks](forensic-crosscheck.md) |
| NT03 | P3 | Development renderer page retains old script fragments | [Markup evidence](forensic-crosscheck.md) |
| NT04 | P3 | Proposal test hashes different newlines | [Fallback diagnostic](forensic-coordinator-results.md) |
| NT05 | P2 | Windows helper cleanup terminates test process | [Isolated run](forensic-release-followup.md) |
| NW02 | P3 | Image tool rejects annotated platform manifest | [Synthetic comparison](forensic-crosscheck.md) |

## Detailed extensions

**NT01 · Windows archive fixture · P3 CONFIRMED, high confidence.** In backend/coordinator/test_app_archive.py:34–38 Writer.file constructs ZipInfo. TestInspect at :87,131–145 expects unsafe_name for case 1. Windows CPython 3.13.2 changes the backslash to a slash before serialization. backend/coordinator/app_archive.py:116–119 sees a safe name. The check at :88–98 rejects the original string directly. Developers get a false failure and lose assurance about which bytes they tested. This does not establish a macOS production defect. Small change with R16, no separate release block. Assert the raw string at the validator boundary and separately use a byte-controlled fixture with a precondition on stored names. Verify normalized and original names on Windows and POSIX, retaining the native macOS package check. Avoid weakening production checks or skipping the entire class.

All Python paths below are relative to backend/coordinator/ and UI paths to frontend/app/. Each finding has high confidence in the observed behavior. No timing rate, native behavior, real user loss or actual model inference is inferred.

**NC04 · P2 CONFIRMED.** All desktop platforms. Unlike R04, a single visible cell suffices. xlsx.py:190–201 _shared_strings and :364–375 _sheet_cells slice formula or value to 4,096 characters without retaining a flag. documents.py:647–657 _extract_xlsx can name skipped sheets but cannot report this missing tail. A long inspection comment can lose a final qualification while its page remains citable. test_execution4a.py:647–728 checks ordinary formulas and archive limits. Below, a 4,099-character inline cell returns 4,096 characters without END. Medium effort with R03–04. Preserve caps, propagate explicit per-cell omission or refuse the oversized cell with its address. Test 4,095/4,096/4,097 for inline, shared and formula cells, including non-ASCII values. Avoid exposing cell contents in errors. Gate complete-reading claims. Re-extract from original after correction.

**NC05 · P2 CONFIRMED.** Standalone all platforms. server.py:4529 calls db.py:985–1022 delete_chat. The busy check and LOCK coordinate submissions, but :1002 and :1020 unlink files before commit. A later permission error or failed transaction restores rows without restoring prior files. Two temporary attachments and an injected second refusal left both rows and one file. This affects one explicitly requested deletion, not arbitrary chats. The original external document remains outside this cleanup. A generated artifact could be the only copy, untested. test_documents.py:1714 covers successful cleanup. High effort. Gate reliable retention and deletion with R77. Commit deletion intent and exact coordinator-owned cleanup records atomically, mark pending cleanup explicitly and retry idempotently on restart. Alternatively stage reversible renames with a durable recovery plan. Prevent orphan retention and never reuse a cleanup name for new content. Fail each unlink and commit in turn. After restart require either a complete usable chat or a visible pending deletion that finishes with no files and no rows.

**NC06 · P2 CONFIRMED.** Deferred worker inference across all requester OSes. proof.py:179–185,213–227 attempt_proof computes remote correctly but maps every non-validation attempt lacking Pod data to a coordinator explanation. server.py:4415–22 serves job_card and app.js:5043–65 displays both source and location. Synthetic remote generation returned paired worker and a coordinator-only explanation simultaneously. No evidence of changed actual routing. test_c10.py:215–241 and test-proof-card.cjs:184–213 cover local and validation behavior. Small effort, gate mesh evidence with R26/NW01. Distinguish absent worker inference Pod metadata from local generation and local sandbox validation. Table-test all four locations with missing evidence, preserving observed Pod IDs and no invented claims. Rebuild display from existing records.

**NC07 · P3 CONFIRMED.** All desktop platforms. server.py:4359–61 invokes serialized chat_messages:3620–47 with attachments. It already loads a by-message map but calls _request_sources:2334–52 on each job-backed user row, rereading job, original message and attachments even with empty reuse lists. SQL trace below measured 7, 34 and 154 SELECTs at 1, 10 and 50 synthetic user turns. No wall-time regression measured. db.LOCK is held across the loop. test_reliability.py:50–85 checks explicit reuse and isolation. Medium effort, follow after R32–33. Bulk-fetch reuse references by scoped job and reuse the attachment map. Assert bounded query batches for 50/500 turns and identical authorized output for deleted, reused and cross-chat inputs. Avoid caching across chats. Independent of the active-job replay cost.

## Additional verification

Same [Windows environment](forensic-verification.md) and working directory. The first command ran 25 tests, all passed, zero skipped. Covers ordinary workbook parsing, fake OCR reply handling, cancellation and synthetic rendering. No real renderer or vision model. The following stdin pipeline exited 0. It returned an explicit formula warning for A1, bare 2 for A2, 64 sheets, empty skipped list, 4,096 characters and missing END. B alone matched once, A+B returned four A results only. This upgrades R03, R04 and R05 to isolated reproduction in the consolidated matrix. A minimal in-memory FTS schema isolates ranking from indexing.

```powershell
python -B -m unittest backend.coordinator.test_execution4a.TestWorkbookReading backend.coordinator.test_ocr.TestReadPage backend.coordinator.test_ocr.TestExtractPdf
@'
import sqlite3,io,zipfile
from backend.coordinator import xlsx as x,retrieval
b=io.BytesIO()
m=x.MAIN[1:-1]
with zipfile.ZipFile(b,'w') as z:
    z.writestr('[Content_Types].xml','<Types/>')
    sheets=''.join(f'<sheet name="S{i}" sheetId="{i}" r:id="r{i}"/>' for i in range(1,66))
    rels=''.join(f'<Relationship Id="r{i}" Target="worksheets/s{i}.xml"/>' for i in range(1,66))
    z.writestr('xl/workbook.xml',f'<workbook xmlns="{m}" xmlns:r="{x.DOC_REL}"><sheets>{sheets}</sheets></workbook>')
    z.writestr('xl/_rels/workbook.xml.rels',f'<Relationships xmlns="{x.PKG_REL[1:-1]}">{rels}</Relationships>')
    cells='<c r="A1"><f t="shared" si="0" ref="A1:A2">B1</f><v>1</v></c></row><row r="2"><c r="A2"><f t="shared" si="0"/><v>2</v></c><c r="B2" t="inlineStr"><is><t>'+'x'*4096+'END</t></is></c>'
    for i in range(1,66):
        z.writestr(f'xl/worksheets/s{i}.xml',f'<worksheet xmlns="{m}"><sheetData><row r="1">{cells}</row></sheetData></worksheet>')
book=x.read(b.getvalue(),'test.xlsx')
a,f,t=book['sheets'][0]['cells']
print(a.display,f.display,len(book['sheets']),book['skipped'],len(t.value),t.value.endswith('END'))
c=sqlite3.connect(':memory:')
c.row_factory=sqlite3.Row
c.executescript('CREATE TABLE document_pages(workspace_id,source_id,filename,page,text); CREATE VIRTUAL TABLE document_pages_fts USING fts5(text);')
for i in range(49):
    s,body=('A','pump') if i<48 else ('B','pump additional details')
    c.execute('INSERT INTO document_pages VALUES (?,?,?,?,?)',('w',s,s,i+1,body))
    c.execute('INSERT INTO document_pages_fts VALUES (?)',(body,))
for ids in [['B'],['A','B']]:
    print(ids,[p.source_id for p in retrieval.search(c,workspace_id='w',source_ids=ids,question='pump')])
c.close()
'@ | python -X utf8 -B -
```

The next pipeline exited 0. NC05 returned 2 rows and 1 file. NC07 returned the SELECT counts above. NC06 returned “paired worker” alongside “not applicable — this attempt ran on the coordinator”. Synthetic jobs were created directly for query counting, without runners. The trace measures read amplification only.

```powershell
@'
from backend.coordinator import db,server,proof
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
from contextlib import closing
with TemporaryDirectory() as d, closing(db.connect(Path(d)/'tmp.db')) as c:
    w=db.new_id()
    chat=db.create_chat(c,w,'temp')
    root=Path(d)/'files'
    for n in (1,2): db.add_attachment(c,root,workspace_id=w,chat_id=chat,filename=str(n)+'.txt',data=b'test')
    original=db._unlink_stored
    def fault(folder,name):
        if len(list(root.iterdir()))==1: raise PermissionError('simulated file lock')
        original(folder,name)
    with patch.object(db,'_unlink_stored',fault):
        try: db.delete_chat(c,chat,root)
        except PermissionError: print('NC05 rows and files',len(db.list_attachments(c,chat_id=chat)),len(list(root.iterdir())))
    s=object.__new__(server.Coordinator)
    s.conn,s.workspace_id=c,w
    for n in (1,10,50):
        ch=db.create_chat(c,w,'temp')
        for i in range(n):
            job=db.create_job(c,workspace_id=w,chat_id=ch,request='test')
            db.add_message(c,ch,'user','test',job_id=job)
        sql=[]
        c.set_trace_callback(sql.append)
        s.chat_messages(ch,with_attachments=True)
        c.set_trace_callback(None)
        print('turns and selects',n,len([q for q in sql if q.strip().upper().startswith('SELECT')]))
attempt=dict(node_id=db.new_id(),attempt_id=db.new_id(),state='completed',route_reason='worker',created_at=db.now())
card=proof.attempt_proof(workspace_id=w,job_id=db.new_id(),attempt=attempt,local_node_id=db.new_id(),validation=None,artifacts=[],citations=[],approval_id=None)
print('NC06',card['where'],card['sources']['pod'])
'@ | python -X utf8 -B -
```
