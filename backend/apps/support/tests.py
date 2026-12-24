"""Tests for Offline Sync, Personalization, Moderation & Support (Phases 15-17)."""
from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from apps.accounts.models import User
from apps.moderation.models import ModerationAction, ModerationReport
from apps.offline.models import SyncQueueEntry
from apps.personalization.models import Recommendation
from apps.support.models import SupportTicket, SupportTicketMessage


class Phases15To17Tests(TestCase):
    def setUp(self) -> None:
        self.user = User.objects.create_user(email="u15@example.com", password="Password123!")

    def test_sync_queue_idempotency_key_unique(self) -> None:
        SyncQueueEntry.objects.create(user=self.user, idempotency_key="sync_key_1", entity_type="note")
        with self.assertRaises(IntegrityError):
            SyncQueueEntry.objects.create(user=self.user, idempotency_key="sync_key_1", entity_type="note")

    def test_recommendation_requires_reason_text(self) -> None:
        with self.assertRaises(ValidationError):
            Recommendation.objects.create(user=self.user, target_type="topic", target_id="t1", reason_text="   ")

    def test_moderation_action_defaults_human_review(self) -> None:
        report = ModerationReport.objects.create(
            reporter=self.user, category="spam", target_type="doubt", target_id="d1"
        )
        action = ModerationAction.objects.create(report=report, decision="flag")
        self.assertTrue(action.requires_human_review)

    def test_support_ticket_internal_notes_hidden_from_user_query(self) -> None:
        t = SupportTicket.objects.create(user=self.user, category="login", subject="OTP issue")
        SupportTicketMessage.objects.create(ticket=t, sender=self.user, body="Public reply", is_internal=False)
        SupportTicketMessage.objects.create(ticket=t, sender=self.user, body="Internal staff note", is_internal=True)
        public_msgs = list(t.messages.filter(is_internal=False).values_list("body", flat=True))
        self.assertEqual(public_msgs, ["Public reply"])
