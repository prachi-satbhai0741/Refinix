# Additional shared connection and Windows evidence

PowerShell from workspace root, Python 3.13.2. No persistent user data. Exact commands follow.

```powershell
python -B -m unittest -v backend.coordinator.test_repo_windows.TestLiveWindowsDevice.test_real_pinned_handles_read_list_and_replace_unicode_paths backend.coordinator.test_paths.PlatformRoots backend.coordinator.test_paths.TestDeviceLabels
@'
from backend.coordinator import db
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from pathlib import Path
from contextlib import closing
with TemporaryDirectory() as d, closing(db.connect(Path(d)/'tmp.db')) as c, ThreadPoolExecutor(1) as pool:
    w=db.new_id()
    chat=db.create_code_conversation(c,w,title='original')['chat_id']
    with db.LOCK:
        c.execute('update chats set title=? where chat_id=?',('should roll back',chat))
        f=pool.submit(db.set_conversation_repo,c,chat,w,None)
        try:
            f.result(timeout=1)
            print('finished while locked')
        except TimeoutError: print('blocked')
        c.rollback()
    print(c.execute('select title from chats where chat_id=?',(chat,)).fetchone()[0])
'@ | python -X utf8 -B -
```

Fifteen unittest passes, zero failures or skips. The Windows Unicode read, list and replace test actually exercised kernel32 against temporary files. Platform root and label tests include simulated environments. This gives narrow native evidence for ordinary paths. This ordinary test does not cover directory lifetime. See [subsequent R48 result](forensic-integration.md).

The separate stdin probe exited 0. The writer finished while db.LOCK was held by the other thread. After rollback the stored title was “should roll back” instead of “original”. This is observed cross-thread commit interference with a synthetic transaction. It does not establish the frequency of a production rollback or corruption of any existing workspace. db.set_conversation_repo:1735–42 enters the same SQLite connection context and exits successfully. The other five named R77 routines already hold the lock. The oracle is that the writer blocks until release and the title stays original. If the implementation changes to separate connections, test isolation directly rather than prescribing the blocking mechanism.
