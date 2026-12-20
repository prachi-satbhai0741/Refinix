import threading
import errno
from unittest.mock import patch

from urllib3.exceptions import ProtocolError

from backend.coordinator import db, hub, models, provisioning
from backend.coordinator.test_provisioning import (
    Base, Pool, Response, ENTRY, SECOND, FILES, WEIGHTS,
)


class TransferRegression(Base):
    def test_retryable_http_response_is_released_before_backoff(self):
        for status in (502, 503, 504):
            with self.subTest(status=status):
                p = self.provisioner()
                operation = provisioning.Operation(ENTRY.id, 'download')
                staged = p._staged(ENTRY, FILES[0])
                staged.parent.mkdir(parents=True, exist_ok=True)
                staged.unlink(missing_ok=True)
                events = []
                response = Response(status)
                with patch.object(response, 'close', side_effect=lambda: events.append('close')), \
                        patch.object(response, 'release_conn', side_effect=lambda: events.append('release')), \
                        patch.object(operation.cancel, 'wait', side_effect=lambda _: events.append('wait')), \
                        patch.object(p._pool, 'request', side_effect=[response, Response(200, WEIGHTS)]):
                    self.assertTrue(p._fetch(FILES[0], staged, operation, p._pool))
                self.assertEqual(events, ['close', 'release', 'wait'])

    def test_retry_exhaustion_keeps_partial_bytes(self):
        pool = Pool()
        p = self.provisioner(pool)
        staged = p._staged(ENTRY, FILES[0])
        staged.parent.mkdir(parents=True)
        staged.write_bytes(WEIGHTS[:17])
        with patch.object(pool, 'request', side_effect=ProtocolError('dropped')) as request:
            result = self.finish(p, lambda: p.start_download(ENTRY.id))
        self.assertEqual(result['state'], 'failed')
        self.assertEqual(request.call_count, provisioning.MAX_STREAM_RETRIES + 1)
        self.assertEqual(staged.read_bytes(), WEIGHTS[:17])
        self.assertIsNone(db.get_model_install(self.conn, ENTRY.id))

    def test_disk_full_aborts_without_retry_or_publication(self):
        pool = Pool()
        p = self.provisioner(pool)
        with patch.object(provisioning.os, 'fsync', side_effect=OSError(errno.ENOSPC, 'disk full')):
            result = self.finish(p, lambda: p.start_download(ENTRY.id))
        self.assertEqual(result['state'], 'failed')
        self.assertEqual(len(pool.requests), 1)
        self.assertIsNone(db.get_model_install(self.conn, ENTRY.id))

    def test_cancellation_during_commit_is_refused(self):
        committing, release = threading.Event(), threading.Event()
        original = db.record_model_install

        def record(*args, **kwargs):
            committing.set()
            release.wait(5)
            return original(*args, **kwargs)

        p = self.provisioner()
        with patch.object(db, 'record_model_install', side_effect=record):
            p.start_download(ENTRY.id)
            try:
                self.assertTrue(committing.wait(5))
                self.assertFalse(p.cancel(ENTRY.id)['cancelled'])
            finally:
                release.set()
                p.wait(5)
        self.assertEqual(p.state()[ENTRY.id]['state'], 'done')
        self.assertIsNotNone(db.get_model_install(self.conn, ENTRY.id))

    def test_cancel_before_commit_transition_prevents_record(self):
        ready, release = threading.Event(), threading.Event()
        p = self.provisioner()
        original = p._record

        def record(*args):
            ready.set()
            release.wait(5)
            return original(*args)

        with patch.object(p, '_record', side_effect=record):
            p.start_download(ENTRY.id)
            try:
                self.assertTrue(ready.wait(5))
                self.assertTrue(p.cancel(ENTRY.id)['cancelled'])
            finally:
                release.set()
                p.wait(5)
        self.assertEqual(p.state()[ENTRY.id]['state'], 'cancelled')
        self.assertIsNone(db.get_model_install(self.conn, ENTRY.id))

    def test_failed_commit_reports_failure(self):
        p = self.provisioner()
        with patch.object(db, 'record_model_install', side_effect=OSError('disk full')):
            result = self.finish(p, lambda: p.start_download(ENTRY.id))
        self.assertEqual(result['state'], 'failed')
        self.assertIsNone(db.get_model_install(self.conn, ENTRY.id))

    def test_owned_pool_reused_and_cleared_after_download(self):
        from unittest.mock import Mock
        pool = Pool()
        pool.clear = Mock()
        p = self.provisioner()
        p._pool = None
        with patch.object(provisioning, '_pool', return_value=pool) as factory:
            result = self.finish(p, lambda: p.start_download(ENTRY.id))
        self.assertEqual(result['state'], 'done', result)
        factory.assert_called_once()
        pool.clear.assert_called_once()
        self.assertEqual(len(pool.requests), len(ENTRY.files))

    def test_owned_hub_pool_cleared_on_error(self):
        from unittest.mock import Mock
        pool = Mock()
        pool.request.return_value.status = 404
        with patch.object(provisioning, '_pool', return_value=pool):
            with self.assertRaises(hub.HubError):
                hub._get('https://huggingface.co/api/models')
        pool.request.return_value.close.assert_called_once()
        pool.request.return_value.release_conn.assert_called_once()
        pool.clear.assert_called_once()

    def test_redirect_cancellation_prevents_next_request(self):
        p = self.provisioner()

        class Redirect(Pool):
            def request(self, method, url, **kwargs):
                self.requests.append(url)
                p.cancel(ENTRY.id)
                return Response(302, headers={'Location': 'https://elsewhere.example/weights'})

        p._pool = Redirect()
        result = self.finish(p, lambda: p.start_download(ENTRY.id))
        self.assertEqual(result['state'], 'cancelled')
        self.assertEqual(p._pool.requests, [FILES[0].url])

    def test_wrong_content_range_preserves_prefix(self):
        class WrongRange(Pool):
            def request(self, method, url, **kwargs):
                return Response(206, WEIGHTS[5000:], {'Content-Range': f'bytes 5000-{len(WEIGHTS)-1}/{len(WEIGHTS)}'})

        p = self.provisioner(WrongRange())
        staged = p._staged(ENTRY, FILES[0])
        staged.parent.mkdir(parents=True)
        staged.write_bytes(WEIGHTS[:4000])
        self.assertEqual(self.finish(p, lambda: p.start_download(ENTRY.id))['state'], 'failed')
        self.assertEqual(staged.read_bytes(), WEIGHTS[:4000])

    def test_stream_drop_resumes_flushed_prefix(self):
        class Broken(Response):
            def stream(self, _size):
                yield WEIGHTS[:3000]
                raise ProtocolError('connection dropped')

        class Recover(Pool):
            def request(self, method, url, **kwargs):
                if not self.requests:
                    self.requests.append((url, kwargs['headers']))
                    return Broken(200)
                if url == FILES[0].url:
                    self.requests.append((url, kwargs['headers']))
                    return Response(206, WEIGHTS[3000:], {'Content-Range': f'bytes 3000-{len(WEIGHTS)-1}/{len(WEIGHTS)}'})
                return super().request(method, url, **kwargs)

        pool = Recover()
        p = self.provisioner(pool)
        result = self.finish(p, lambda: p.start_download(ENTRY.id))
        self.assertEqual(result['state'], 'done', result)
        self.assertEqual(pool.requests[1][1], {'Range': 'bytes=3000-'})
        self.assertEqual(self.installed('weights.gguf').read_bytes(), WEIGHTS)


class QueueRegression(Base):
    def test_thread_start_failure_allows_same_model_retry(self):
        p = self.provisioner()
        with patch.object(threading.Thread, 'start', side_effect=RuntimeError('no threads')):
            result = self.finish(p, lambda: p.start_download(ENTRY.id))
        self.assertEqual(result['state'], 'failed')
        self.assertIsNotNone(result['finished_at'])
        self.assertEqual(p.active(), [])
        self.assertIsNone(p._thread)
        self.assertEqual(self.finish(p, lambda: p.start_download(ENTRY.id))['state'], 'done')

    def test_queued_thread_start_failure_does_not_strand_successor(self):
        p = self.provisioner()
        ready, release = threading.Event(), threading.Event()
        first = provisioning.Operation(ENTRY.id, 'download')
        second = provisioning.Operation(SECOND.id, 'download')
        third = provisioning.Operation('third', 'download')
        real_start = threading.Thread.start
        starts = []

        def start(thread):
            starts.append(thread)
            if len(starts) == 2:
                raise OSError('no threads')
            real_start(thread)

        def first_work():
            ready.set()
            release.wait(5)

        with patch.object(threading.Thread, 'start', autospec=True, side_effect=start):
            p._begin(first, first_work)
            try:
                self.assertTrue(ready.wait(5))
                p._begin(second, lambda: self.fail('failed launch must not run work'))
                p._begin(third, lambda: None)
            finally:
                release.set()
                p.wait(5)
        self.assertEqual([first.state, second.state, third.state], ['done', 'failed', 'done'])
        self.assertEqual(p.active(), [])
        self.assertIsNone(p._thread)

    def test_failure_hands_off_to_queued_download_once(self):
        started, release = threading.Event(), threading.Event()
        p = self.provisioner()
        original = p._download
        calls = []

        def download(entry, operation):
            calls.append(entry.id)
            if entry == ENTRY:
                started.set()
                release.wait(5)
                raise OSError("interrupted")
            original(entry, operation)

        with patch.object(p, '_download', side_effect=download):
            p.start_download(ENTRY.id)
            try:
                self.assertTrue(started.wait(5))
                self.assertEqual(p.start_download(SECOND.id)['state'], 'queued')
            finally:
                release.set()
                p.wait(5)
        self.assertEqual(calls, [ENTRY.id, SECOND.id])
        self.assertEqual(p.state()[ENTRY.id]['state'], 'failed')
        self.assertEqual(p.state()[SECOND.id]['state'], 'done')

    def setUp(self):
        super().setUp()
        patcher = patch.object(models, "entry_for", side_effect=lambda m: {
            ENTRY.id: ENTRY, SECOND.id: SECOND}.get(m))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_enqueue_after_queue_handoff(self):
        exited_target, release = threading.Event(), threading.Event()
        real_thread = threading.Thread

        class DelayedExit(real_thread):
            def run(self):
                super().run()
                exited_target.set()
                release.wait(5)

        p = self.provisioner()
        with patch.object(provisioning.threading, 'Thread', DelayedExit):
            p.start_download(ENTRY.id)
            try:
                self.assertTrue(exited_target.wait(5))
                p.start_download(SECOND.id)
            finally:
                release.set()
                p.wait(5)
        self.assertEqual(p.state()[SECOND.id]['state'], 'done')
