# -*- coding: utf-8 -*-
from __future__ import annotations

import asyncio
import unittest
from types import SimpleNamespace

from astrbot.api.message_components import At, Plain

from astrbot_plugin_private_companion.command_handlers import CommandHandlersMixin
from astrbot_plugin_private_companion.event_dispatch import EventDispatchMixin


class _FakeEvent:
    def __init__(
        self,
        message: str = "/陪伴群 状态",
        sender_id: str = "10001",
        components: list[object] | None = None,
        at_all: bool = False,
    ) -> None:
        self.message_str = message
        self.sender_id = sender_id
        self.message_obj = SimpleNamespace(message=components or [])
        self.at_all = at_all
        self.stopped = False

    @staticmethod
    def plain_result(text: str) -> str:
        return text

    @staticmethod
    def chain_result(chain: list[object]) -> list[object]:
        return chain

    def get_sender_id(self) -> str:
        return self.sender_id

    def stop_event(self) -> None:
        self.stopped = True


class _GroupCommandHarness(CommandHandlersMixin):
    group_access_mode = "whitelist"

    def __init__(self, *, global_enabled: bool, allowed: bool) -> None:
        self.enable_group_companion = global_enabled
        self.allowed = allowed

    @staticmethod
    def _extract_group_id_from_event(_event) -> str:
        return "300000001"

    def _group_allowed_by_access_mode(self, _group_id: str) -> bool:
        return self.allowed

    @staticmethod
    def _configured_group_blacklist_ids() -> list[str]:
        return []


class _GroupRelationshipHarness(_GroupCommandHarness):
    def __init__(
        self,
        *,
        group_enabled: bool = True,
        relationship_enabled: bool = True,
        identity_available: bool = True,
        context_error: Exception | None = None,
        read_error: Exception | None = None,
        read_generation: str = "new",
        read_code: str = "",
        stage_key: str = "familiar",
        relationship_score: int = -1000,
        relationship_mode: str = "normal",
        missing_unified_identity: bool = False,
        confirm_ok: bool = True,
        attach_error_after_identity: bool = False,
        mutate_relationship_during_confirm: bool = False,
    ) -> None:
        super().__init__(global_enabled=True, allowed=True)
        self._data_lock = asyncio.Lock()
        self.enable_custom_relationship_stage_policy = relationship_enabled
        self.enable_group_relationship_affinity = False
        self.relationship_stage_policy = [{"key": "familiar", "label": "老熟人"}]
        self.data = {
            "users": {
                "10001": {
                    "user_id": "10001",
                    "identity_subject_id": "10001",
                    "unified_person_id": "" if missing_unified_identity else "person-10001",
                    "relationship_score": relationship_score,
                    "relationship_mode": relationship_mode,
                }
            }
        }
        self.group = {"group_id": "300000001", "enabled": group_enabled}
        self.identity_available = identity_available
        self.context_error = context_error
        self.read_error = read_error
        self.read_generation = read_generation
        self.read_code = read_code
        self.stage_key = stage_key
        self.read_calls: list[dict[str, object]] = []
        self.read_while_locked = False
        self.identity_attach_calls: list[dict[str, object]] = []
        self.relationship_snapshots: list[dict[str, object]] = []
        self.scheduled_saves: list[set[str]] = []
        self.confirm_ok = confirm_ok
        self.attach_error_after_identity = attach_error_after_identity
        self.snapshot_confirmations: list[dict[str, object]] = []
        self.mutate_relationship_during_confirm = mutate_relationship_during_confirm

    def _get_group(self, _group_id: str) -> dict[str, object]:
        return self.group

    @staticmethod
    def _private_user_id_for_event(_event: _FakeEvent, sender_id: str) -> str:
        return sender_id

    @staticmethod
    def _canonical_private_user_id(sender_id: str) -> str:
        return sender_id

    @staticmethod
    def _event_self_id(_event: _FakeEvent) -> str:
        return "bot-1"

    @staticmethod
    def _event_scene_signals(event: _FakeEvent) -> dict[str, object]:
        targets = [
            {"user_id": str(component.qq), "is_bot": str(component.qq) == "bot-1"}
            for component in event.message_obj.message
            if isinstance(component, At)
        ]
        return {"at_targets": targets, "at_all": event.at_all, "unresolved_at": False}

    def _req041_scoped_context_for_user(self, user, **kwargs):
        if self.context_error is not None:
            raise self.context_error
        if not self.identity_available:
            return None
        return {"identity_id": user["unified_person_id"], **kwargs}

    def _req041_relationship_read_view(self, event, user, **kwargs):
        existing = getattr(event, "req041_relationship_read_view", None)
        if isinstance(existing, dict):
            return existing
        self.read_while_locked = self._data_lock.locked()
        self.read_calls.append({"user": dict(user), **kwargs})
        if self.context_error is not None:
            raise self.context_error
        if self.read_error is not None:
            raise self.read_error
        if not self.identity_available:
            view = {
                **user,
                "req041_read_generation": "legacy",
                "req041_read_code": "identity_pending",
                "req041_read_rolled_back": False,
            }
            event.req041_relationship_read_view = view
            return view
        read_code = self.read_code or (
            "new_generation" if self.read_generation == "new" else "legacy_generation"
        )
        if self.read_generation == "new":
            view = {
                **user,
                "relationship_score": 0,
                "req041_relationship_stage_key": self.stage_key,
                "req041_read_generation": "new",
                "req041_read_code": read_code,
                "req041_read_rolled_back": False,
            }
        else:
            view = {
                **user,
                "req041_read_generation": self.read_generation,
                "req041_read_code": read_code,
                "req041_read_rolled_back": False,
            }
        event.req041_relationship_read_view = view
        return view

    def _req036_attach_unified_profile_context(self, event, **kwargs):
        user = kwargs.get("user")
        self.identity_attach_calls.append({**kwargs, "user": user})
        if not isinstance(user, dict):
            return {"state": "identity_pending", "code": "identity_pending"}
        user["unified_person_id"] = "person-10001"
        if self.attach_error_after_identity:
            raise RuntimeError("group_overlay_write_failed")
        return {
            "state": "profile_exact",
            "code": "profile_exact",
            "person_id": "person-10001",
        }

    def _req041_emit_relationship_snapshot(self, user, **kwargs):
        self.relationship_snapshots.append({"user": user, **kwargs})
        return {
            "status": "enqueued",
            "code": "relationship_snapshot_enqueued",
            "source_revision": 1,
        }

    async def _req041_confirm_relationship_snapshot(self, user, emitted):
        self.snapshot_confirmations.append({"user": user, "emitted": emitted})
        if self.mutate_relationship_during_confirm:
            self.data["users"]["10001"]["relationship_score"] += 1
        return {"ok": self.confirm_ok, "code": "confirmed" if self.confirm_ok else "timeout"}

    def _schedule_data_save(self, *, sections):
        self.scheduled_saves.append(set(sections))


class _SceneSignalHarness(EventDispatchMixin):
    @staticmethod
    def _event_self_id(_event: _FakeEvent) -> str:
        return "bot-1"

    @staticmethod
    def persona_setting(key: str, default: str = "") -> str:
        return "陪伴Bot" if key == "bot_name" else default


class GroupCompanionCommandStatusTests(unittest.IsolatedAsyncioTestCase):
    @staticmethod
    async def _responses(harness: _GroupCommandHarness) -> list[str]:
        return [item async for item in harness._group_companion_command_impl(_FakeEvent())]

    async def test_global_switch_off_is_not_reported_as_missing_whitelist(self) -> None:
        responses = await self._responses(_GroupCommandHarness(global_enabled=False, allowed=True))

        self.assertEqual(1, len(responses))
        self.assertIn("总开关当前关闭", responses[0])
        self.assertNotIn("没有加入群聊陪伴白名单", responses[0])

    async def test_whitelist_rejection_is_still_reported_when_global_switch_is_on(self) -> None:
        responses = await self._responses(_GroupCommandHarness(global_enabled=True, allowed=False))

        self.assertEqual(["这个群还没有加入群聊陪伴白名单，暂时不启用。"], responses)


class GroupCompanionRelationshipTests(unittest.IsolatedAsyncioTestCase):
    @staticmethod
    async def _responses(
        harness: _GroupRelationshipHarness,
        message: str = "/陪伴群 好感度",
        event: _FakeEvent | None = None,
    ) -> list[object]:
        event = event or _FakeEvent(message)
        return [item async for item in harness._group_companion_command_impl(event)]

    async def test_returns_only_custom_stage_label_and_mentions_sender(self) -> None:
        harness = _GroupRelationshipHarness()

        responses = await self._responses(harness)

        self.assertEqual(1, len(responses))
        chain = responses[0]
        self.assertEqual(["At", "Plain"], [type(item).__name__ for item in chain])
        self.assertIsInstance(chain[0], At)
        self.assertEqual("10001", str(chain[0].qq))
        self.assertIsInstance(chain[1], Plain)
        self.assertEqual("，你和我的当前关系是「老熟人」", chain[1].text)
        self.assertNotIn("-1000", chain[1].text)
        self.assertNotIn("分数", chain[1].text)
        self.assertEqual("group_member", harness.read_calls[0]["kind"])
        self.assertFalse(harness.read_while_locked)

    async def test_rejects_every_query_argument_without_reading_another_user(self) -> None:
        harness = _GroupRelationshipHarness()

        text_argument = await self._responses(harness, "/陪伴群 好感度 其他人")
        event = _FakeEvent("/陪伴群 好感度", components=[At(qq="other-user")])
        component_argument = [
            item async for item in harness._group_companion_command_impl(event)
        ]

        self.assertEqual(["只能查询自己的关系称谓。"], text_argument)
        self.assertEqual(["只能查询自己的关系称谓。"], component_argument)
        self.assertEqual([], harness.read_calls)

    async def test_missing_account_uses_initial_stage_without_creating_one(self) -> None:
        harness = _GroupRelationshipHarness(read_generation="legacy", relationship_score=0)
        before = dict(harness.data["users"]["10001"])

        responses = await self._responses(harness)

        text = responses[0][1].text
        self.assertIn("「初识」", text)
        self.assertEqual(before, harness.data["users"]["10001"])

    async def test_missing_user_profile_uses_initial_stage_without_creating_one(self) -> None:
        harness = _GroupRelationshipHarness()
        harness.data["users"].clear()

        responses = await self._responses(harness)

        self.assertIn("「初识」", responses[0][1].text)
        self.assertEqual({}, harness.data["users"])

    async def test_unavailable_or_malformed_user_storage_does_not_guess_initial_stage(self) -> None:
        missing_id = _GroupRelationshipHarness()
        missing_id._private_user_id_for_event = lambda *_args: ""
        malformed_store = _GroupRelationshipHarness()
        malformed_store.data["users"] = None
        malformed_user = _GroupRelationshipHarness()
        malformed_user.data["users"]["10001"] = None

        responses = [
            await self._responses(missing_id),
            await self._responses(malformed_store),
            await self._responses(malformed_user),
        ]

        self.assertEqual(
            [["暂时无法查询关系称谓。"]] * 3,
            responses,
        )

    async def test_legacy_read_does_not_require_optional_scoped_memory_bridge(self) -> None:
        harness = _GroupRelationshipHarness(
            read_generation="legacy",
            relationship_score=3,
        )
        harness._req041_scoped_context_for_user = lambda *_args, **_kwargs: None

        responses = await self._responses(harness)

        self.assertIn("「初识」", responses[0][1].text)
        self.assertEqual(1, len(harness.read_calls))

    async def test_failed_router_fallback_does_not_publish_legacy_stage(self) -> None:
        responses = await self._responses(
            _GroupRelationshipHarness(
                read_generation="legacy",
                read_code="relationship_store_unavailable",
                relationship_score=321,
            )
        )

        self.assertEqual(["暂时无法查询关系称谓。"], responses)

    async def test_mismatched_or_unknown_router_outcome_does_not_publish_stage(self) -> None:
        outcomes = (
            _GroupRelationshipHarness(read_generation="new", read_code="legacy_generation"),
            _GroupRelationshipHarness(read_generation="legacy", read_code="new_generation"),
            _GroupRelationshipHarness(read_generation="unknown", read_code="legacy_generation"),
        )

        responses = [await self._responses(harness) for harness in outcomes]

        self.assertEqual([["暂时无法查询关系称谓。"]] * 3, responses)

    async def test_identity_context_or_read_failure_does_not_fake_a_stage(self) -> None:
        missing_identity = await self._responses(
            _GroupRelationshipHarness(identity_available=False)
        )
        context_failure = await self._responses(
            _GroupRelationshipHarness(context_error=RuntimeError("registry_unavailable"))
        )
        read_failure = await self._responses(
            _GroupRelationshipHarness(read_error=RuntimeError("database_unavailable"))
        )

        self.assertEqual(["暂时无法查询关系称谓。"], missing_identity)
        self.assertEqual(["暂时无法查询关系称谓。"], context_failure)
        self.assertEqual(["暂时无法查询关系称谓。"], read_failure)

    async def test_respects_group_and_relationship_master_switches(self) -> None:
        group_off = await self._responses(_GroupRelationshipHarness(group_enabled=False))
        relationship_off = await self._responses(
            _GroupRelationshipHarness(relationship_enabled=False)
        )

        self.assertEqual(["本群群聊陪伴当前关闭，暂时无法查询关系称谓。"], group_off)
        self.assertEqual(["好感度功能当前未开启。"], relationship_off)

    async def test_legacy_generation_uses_legacy_score_stage(self) -> None:
        responses = await self._responses(
            _GroupRelationshipHarness(read_generation="legacy", relationship_score=321)
        )

        self.assertEqual("，你和我的当前关系是「老熟人」", responses[0][1].text)

    async def test_missing_unified_identity_is_repaired_from_exact_current_event(self) -> None:
        harness = _GroupRelationshipHarness(
            missing_unified_identity=True,
            read_generation="legacy",
            relationship_score=321,
        )

        responses = await self._responses(harness)

        self.assertEqual("，你和我的当前关系是「老熟人」", responses[0][1].text)
        stored_user = harness.data["users"]["10001"]
        self.assertEqual("person-10001", stored_user["unified_person_id"])
        self.assertIsNot(stored_user, harness.identity_attach_calls[0]["user"])
        self.assertEqual("300000001", harness.identity_attach_calls[0]["group_id"])
        self.assertEqual("group_relationship_query", harness.identity_attach_calls[0]["source"])
        self.assertEqual(
            "group_relationship_identity_repair",
            harness.relationship_snapshots[0]["reason_code"],
        )
        self.assertIn({"users", "unified_person"}, harness.scheduled_saves)
        self.assertEqual(1, len(harness.snapshot_confirmations))

    async def test_identity_repair_clears_stale_pending_view_before_reread(self) -> None:
        harness = _GroupRelationshipHarness(
            missing_unified_identity=True,
            read_generation="legacy",
            relationship_score=321,
        )
        event = _FakeEvent("/陪伴群 好感度")
        event.req041_relationship_read_view = {
            "req041_read_generation": "legacy",
            "req041_read_code": "identity_pending",
        }

        responses = await self._responses(harness, event=event)

        self.assertEqual("，你和我的当前关系是「老熟人」", responses[0][1].text)
        self.assertEqual(1, len(harness.read_calls))

    async def test_failed_snapshot_confirmation_does_not_publish_stale_stage(self) -> None:
        harness = _GroupRelationshipHarness(
            missing_unified_identity=True,
            read_generation="new",
            relationship_score=321,
            confirm_ok=False,
        )

        first = await self._responses(harness)
        second = await self._responses(harness)

        self.assertEqual(["暂时无法查询关系称谓。"], first)
        self.assertEqual(["暂时无法查询关系称谓。"], second)
        self.assertEqual([], harness.read_calls)
        self.assertEqual(2, len(harness.identity_attach_calls))
        self.assertEqual(2, len(harness.snapshot_confirmations))
        self.assertEqual("", harness.data["users"]["10001"]["unified_person_id"])
        self.assertEqual([], harness.scheduled_saves)

    async def test_partial_identity_attachment_does_not_mutate_stored_user(self) -> None:
        harness = _GroupRelationshipHarness(
            missing_unified_identity=True,
            attach_error_after_identity=True,
        )

        responses = await self._responses(harness)

        self.assertEqual(["暂时无法查询关系称谓。"], responses)
        self.assertEqual("", harness.data["users"]["10001"]["unified_person_id"])
        self.assertEqual([], harness.relationship_snapshots)
        self.assertEqual([], harness.scheduled_saves)

    async def test_relationship_change_during_confirmation_aborts_identity_commit(self) -> None:
        harness = _GroupRelationshipHarness(
            missing_unified_identity=True,
            read_generation="new",
            relationship_score=321,
            mutate_relationship_during_confirm=True,
        )

        responses = await self._responses(harness)

        self.assertEqual(["暂时无法查询关系称谓。"], responses)
        self.assertEqual("", harness.data["users"]["10001"]["unified_person_id"])
        self.assertEqual(322, harness.data["users"]["10001"]["relationship_score"])
        self.assertEqual([], harness.read_calls)
        self.assertEqual([], harness.scheduled_saves)

    async def test_rejects_at_all_but_allows_bot_mention(self) -> None:
        harness = _GroupRelationshipHarness()
        at_all = _FakeEvent("/陪伴群 好感度", at_all=True)
        at_bot = _FakeEvent("/陪伴群 好感度", components=[At(qq="bot-1")])

        at_all_responses = [
            item async for item in harness._group_companion_command_impl(at_all)
        ]
        at_bot_responses = [
            item async for item in harness._group_companion_command_impl(at_bot)
        ]

        self.assertEqual(["只能查询自己的关系称谓。"], at_all_responses)
        self.assertEqual(["At", "Plain"], [type(item).__name__ for item in at_bot_responses[0]])
        self.assertEqual(1, len(harness.read_calls))

    async def test_rejects_foreign_target_even_if_scene_parser_calls_it_bot(self) -> None:
        harness = _GroupRelationshipHarness()
        harness._event_scene_signals = lambda _event: {
            "self_id": "bot-1",
            "at_targets": [{"user_id": "other-user", "is_bot": True}],
            "at_all": False,
        }

        responses = await self._responses(harness)

        self.assertEqual(["只能查询自己的关系称谓。"], responses)
        self.assertEqual([], harness.read_calls)

    async def test_rejects_name_only_bot_mention_without_concrete_target_id(self) -> None:
        harness = _GroupRelationshipHarness()
        harness._event_scene_signals = lambda _event: {
            "self_id": "bot-1",
            "at_targets": [],
            "at_all": False,
            "unresolved_at": True,
        }

        responses = await self._responses(harness)

        self.assertEqual(["只能查询自己的关系称谓。"], responses)
        self.assertEqual([], harness.read_calls)

    def test_scene_parser_marks_name_only_bot_mention_as_unresolved(self) -> None:
        name_only_at = type("At", (), {"name": "陪伴Bot"})()
        event = _FakeEvent(components=[name_only_at])

        signals = _SceneSignalHarness()._event_scene_signals(event)

        self.assertTrue(signals["unresolved_at"])
        self.assertEqual("bot-1", signals["at_targets"][0]["user_id"])
        self.assertTrue(signals["at_targets"][0]["is_bot"])

    async def test_owner_exclusive_mode_is_not_disclosed_in_group(self) -> None:
        responses = await self._responses(
            _GroupRelationshipHarness(
                stage_key="deeply_bonded",
                relationship_mode="owner_exclusive",
            )
        )

        text = responses[0][1].text
        self.assertIn("「深度联结」", text)
        self.assertNotIn("专属", text)
        self.assertNotIn("主人", text)


if __name__ == "__main__":
    unittest.main()
