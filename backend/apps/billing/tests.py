"""Tests for Billing, Rewards, Portals & Security Invariants (Phases 11-14)."""
from __future__ import annotations

from decimal import Decimal
from django.db import IntegrityError
from django.test import TestCase

from apps.accounts.models import User
from apps.billing.models import Invoice, PaymentOrder, Plan, WebhookEvent
from apps.portals.models import ParentStudentLink
from apps.rewards.models import BalanceType, RewardLedger


class Phases11To14Tests(TestCase):
    def setUp(self) -> None:
        self.student = User.objects.create_user(email="pay@example.com", password="Password123!")
        self.parent = User.objects.create_user(email="parent@example.com", password="Password123!")
        self.plan = Plan.objects.create(slug="pro", name="Pro", price_inr=Decimal("299.00"))

    def test_payment_order_has_no_raw_card_cvv_or_upi_pin_fields(self) -> None:
        field_names = {f.name.lower() for f in PaymentOrder._meta.get_fields()}
        for forbidden in ("card_number", "cvv", "upi_pin", "bank_password"):
            self.assertNotIn(forbidden, field_names)

    def test_invoice_cannot_be_deleted(self) -> None:
        order = PaymentOrder.objects.create(
            user=self.student, plan=self.plan, gateway_order_id="order_test_1", amount_inr=Decimal("299.00")
        )
        inv = Invoice.objects.create(
            order=order, invoice_number="SV-2026-0001", subtotal_inr=Decimal("253.39"), gst_inr=Decimal("45.61"), total_inr=Decimal("299.00")
        )
        with self.assertRaises(ValueError):
            inv.delete()

    def test_webhook_event_id_is_idempotent_unique(self) -> None:
        WebhookEvent.objects.create(gateway="razorpay", event_id="evt_unique_1", signature_valid=True)
        with self.assertRaises(IntegrityError):
            WebhookEvent.objects.create(gateway="razorpay", event_id="evt_unique_1", signature_valid=True)

    def test_reward_ledger_is_append_only_and_separated(self) -> None:
        entry = RewardLedger.objects.create(
            user=self.student,
            balance_type=BalanceType.LEARNING_POINTS,
            amount=Decimal("20.00"),
            reference_key="lesson_done_1",
            reason="Completed verified lesson",
        )
        with self.assertRaises(ValueError):
            entry.amount = Decimal("9999.00")
            entry.save()
        with self.assertRaises(ValueError):
            entry.delete()

    def test_parent_student_link_defaults_pending_consent(self) -> None:
        link = ParentStudentLink.objects.create(parent=self.parent, student=self.student)
        self.assertEqual(link.status, "pending")
