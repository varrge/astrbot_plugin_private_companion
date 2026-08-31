from __future__ import annotations

import asyncio
import unittest

from astrbot_plugin_private_companion.main import PrivateCompanionPlugin


class _Outbox:
    def __init__(self) -> None:
        self.revision = 0

    def applied_revision(self, stream: str, epoch: str) -> int:
        assert stream == "relationship:person-1"
        assert epoch == "epoch-1"
        return self.revision


class _Coordinator:
    def __init__(self, *, error: Exception | None = None) -> None:
        self.error = error

    def status(self) -> dict[str, str]:
        if self.error is not None:
            raise self.error
        return {"migration_epoch": "epoch-1"}


class _Harness:
    _req041_confirm_relationship_snapshot = (
        PrivateCompanionPlugin._req041_confirm_relationship_snapshot
    )

    def __init__(
        self,
        *,
        apply: bool,
        keep_replaying: bool = False,
        clear_task_after_apply: bool = False,
        cancel_replay: bool = False,
    ) -> None:
        self.apply = apply
        self.keep_replaying = keep_replaying
        self.clear_task_after_apply = clear_task_after_apply
        self.cancel_replay = cancel_replay
        self.req041_migration_outbox = _Outbox()
        self.req041_migration_coordinator = _Coordinator()
        self._req041_replay_task = None

    def _req041_schedule_replay(self) -> None:
        async def replay() -> None:
            await asyncio.sleep(0)
            if self.apply:
                self.req041_migration_outbox.revision = 2
            if self.clear_task_after_apply:
                self._req041_replay_task = None
            if self.cancel_replay:
                asyncio.current_task().cancel()
                await asyncio.sleep(0)
            if self.keep_replaying:
                await asyncio.Event().wait()

        self._req041_replay_task = asyncio.create_task(replay())


class RelationshipSnapshotConfirmationTests(unittest.IsolatedAsyncioTestCase):
    async def test_waits_for_the_emitted_revision_to_be_applied(self) -> None:
        result = await _Harness(apply=True)._req041_confirm_relationship_snapshot(
            {"unified_person_id": "person-1"},
            {"status": "enqueued", "source_revision": 2},
        )

        self.assertEqual(
            {"ok": True, "code": "relationship_snapshot_applied"},
            result,
        )

    async def test_unapplied_revision_is_not_reported_as_success(self) -> None:
        result = await _Harness(apply=False)._req041_confirm_relationship_snapshot(
            {"unified_person_id": "person-1"},
            {"status": "duplicate", "source_revision": 2},
        )

        self.assertEqual(
            {"ok": False, "code": "relationship_snapshot_not_applied"},
            result,
        )

    async def test_returns_when_target_revision_is_applied_before_global_replay_finishes(self) -> None:
        harness = _Harness(apply=True, keep_replaying=True)

        result = await harness._req041_confirm_relationship_snapshot(
            {"unified_person_id": "person-1"},
            {"status": "enqueued", "source_revision": 2},
        )

        self.assertEqual(
            {"ok": True, "code": "relationship_snapshot_applied"},
            result,
        )
        self.assertFalse(harness._req041_replay_task.done())
        harness._req041_replay_task.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await harness._req041_replay_task

    async def test_coordinator_failure_is_returned_instead_of_escaping(self) -> None:
        harness = _Harness(apply=False)
        harness.req041_migration_coordinator = _Coordinator(
            error=RuntimeError("coordinator unavailable")
        )

        result = await harness._req041_confirm_relationship_snapshot(
            {"unified_person_id": "person-1"},
            {"status": "enqueued", "source_revision": 2},
        )

        self.assertFalse(result["ok"])
        self.assertIn("coordinator unavailable", result["code"])

    async def test_cleared_replay_reference_rechecks_applied_revision(self) -> None:
        result = await _Harness(
            apply=True,
            clear_task_after_apply=True,
        )._req041_confirm_relationship_snapshot(
            {"unified_person_id": "person-1"},
            {"status": "enqueued", "source_revision": 2},
        )

        self.assertEqual(
            {"ok": True, "code": "relationship_snapshot_applied"},
            result,
        )

    async def test_cancelled_replay_does_not_cancel_page_request(self) -> None:
        result = await _Harness(
            apply=False,
            cancel_replay=True,
        )._req041_confirm_relationship_snapshot(
            {"unified_person_id": "person-1"},
            {"status": "enqueued", "source_revision": 2},
        )

        self.assertEqual(
            {"ok": False, "code": "relationship_snapshot_replay_cancelled"},
            result,
        )


if __name__ == "__main__":
    unittest.main()
