"""Tests for real transactional Refer & Earn (₹1,000/day cap), Wallet & Withdrawal."""
from decimal import Decimal

from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from .models import BalanceType, ReferralRecord
from .services import (
    admin_process_withdrawal,
    apply_referral_code,
    get_balance,
    get_or_create_referral_code,
    qualify_and_reward_referral,
    request_withdrawal,
)


class ReferAndEarnWalletWithdrawalTests(TestCase):
    def setUp(self):
        self.referrer = User.objects.create_user(email="ref_owner@example.com", password="Password123!")
        self.friend1 = User.objects.create_user(email="ref_f1@example.com", password="Password123!")
        self.friend2 = User.objects.create_user(email="ref_f2@example.com", password="Password123!")
        self.admin = User.objects.create_user(email="ref_admin@example.com", password="Password123!", is_staff=True)
        self.code = get_or_create_referral_code(self.referrer).code

    def test_self_referral_and_duplicate_blocked(self):
        with self.assertRaises(ValueError):
            apply_referral_code(self.referrer, self.code)

        rec = apply_referral_code(self.friend1, self.code)
        self.assertEqual(rec.status, "pending")
        with self.assertRaises(ValueError):
            apply_referral_code(self.friend1, self.code)

    def test_1000_reward_idempotent_and_daily_cap_enforced(self):
        r1 = apply_referral_code(self.friend1, self.code)
        r1 = qualify_and_reward_referral(r1)
        self.assertEqual(r1.status, "rewarded")
        self.assertEqual(r1.reward_amount_inr, Decimal("1000.00"))
        self.assertEqual(get_balance(self.referrer, BalanceType.REFERRAL_REWARDS), Decimal("1000.00"))

        # Re-qualifying must NOT double credit
        r1_again = qualify_and_reward_referral(r1)
        self.assertEqual(get_balance(self.referrer, BalanceType.REFERRAL_REWARDS), Decimal("1000.00"))

        # Second referral on same day hits ₹1,000 daily cap
        r2 = apply_referral_code(self.friend2, self.code)
        r2 = qualify_and_reward_referral(r2)
        self.assertEqual(r2.status, "capped")
        self.assertEqual(get_balance(self.referrer, BalanceType.REFERRAL_REWARDS), Decimal("1000.00"))

    def test_withdrawal_deducts_balance_and_reject_auto_refunds(self):
        r1 = qualify_and_reward_referral(apply_referral_code(self.friend1, self.code))
        self.assertEqual(r1.status, "rewarded")

        # Below minimum blocked
        with self.assertRaises(ValueError):
            request_withdrawal(self.referrer, amount_inr=50, payout_method="upi", payout_destination="saheb@upi")

        # Valid withdrawal immediately holds balance
        w1 = request_withdrawal(self.referrer, amount_inr=600, payout_method="upi", payout_destination="saheb@upi")
        self.assertEqual(w1.status, "pending")
        self.assertEqual(get_balance(self.referrer, BalanceType.REFERRAL_REWARDS), Decimal("400.00"))

        # Double-spend / exceeding remaining balance blocked
        with self.assertRaises(ValueError):
            request_withdrawal(self.referrer, amount_inr=500, payout_method="upi", payout_destination="saheb@upi")

        # Admin rejection auto-refunds exact ₹600
        admin_process_withdrawal(w1, action="rejected", actor=self.admin, notes="UPI name mismatch")
        self.assertEqual(get_balance(self.referrer, BalanceType.REFERRAL_REWARDS), Decimal("1000.00"))

        # New withdrawal approved & marked paid
        w2 = request_withdrawal(self.referrer, amount_inr=1000, payout_method="bank", payout_destination="123456789012")
        admin_process_withdrawal(w2, action="paid", actor=self.admin, payout_reference="UTR123456")
        self.assertEqual(get_balance(self.referrer, BalanceType.REFERRAL_REWARDS), Decimal("0.00"))

    def test_referral_dashboard_and_withdraw_api_end_to_end(self):
        f_client = APIClient()
        f_client.force_authenticate(user=self.friend1)
        apply_res = f_client.post("/api/v1/rewards/referral/apply/", {"code": self.code}, format="json")
        self.assertEqual(apply_res.status_code, 201)

        rec = ReferralRecord.objects.get(referred_user=self.friend1)
        qualify_and_reward_referral(rec)

        r_client = APIClient()
        r_client.force_authenticate(user=self.referrer)
        dash = r_client.get("/api/v1/rewards/referral/dashboard/")
        self.assertEqual(dash.status_code, 200)
        self.assertEqual(dash.data["data"]["wallet"]["referral_balance_inr"], "1000.00")

        w_res = r_client.post(
            "/api/v1/rewards/referral/withdraw/",
            {"amount_inr": "500.00", "payout_method": "upi", "payout_destination": "user@upi"},
            format="json",
        )
        self.assertEqual(w_res.status_code, 201)
        self.assertEqual(w_res.data["data"]["remaining_balance_inr"], "500.00")
        self.assertNotEqual(w_res.data["data"]["payout_destination_masked"], "user@upi")
