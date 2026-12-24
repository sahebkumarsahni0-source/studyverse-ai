import React, { useEffect, useState } from "react";
import { api } from "../api/client";
import { IconCheck, IconCopy, IconTrophy, IconWallet } from "../components/Icons";
import { EmptyState, SectionHeader, StatCard } from "../components/UIPrimitives";

interface DashboardData {
  referral_code: string;
  config: {
    reward_per_referral_inr: string;
    daily_earning_cap_inr: string;
    min_withdrawal_inr: string;
  };
  wallet: {
    balance_inr: string;
    today_earned_inr: string;
    daily_remaining_inr: string;
  };
  referrals: Array<{ id: string; referred_email?: string; status: string; reward_amount_inr: string; created_at: string }>;
  withdrawals: Array<{ id: string; amount_inr: string; method: string; destination: string; status: string; created_at: string }>;
}

export const ReferAndEarnPage: React.FC = () => {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [applyCode, setApplyCode] = useState("");
  const [amount, setAmount] = useState("");
  const [method, setMethod] = useState<"UPI" | "BANK">("UPI");
  const [destination, setDestination] = useState("");
  const [msg, setMsg] = useState<{ type: "success" | "warn" | "error"; text: string } | null>(null);
  const [copied, setCopied] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.get<DashboardData>("/api/v1/rewards/referral/dashboard/");
      if (res.success && res.data) {
        setData(res.data);
      }
    } catch {
      // Unauthenticated or server offline
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const copyCode = () => {
    if (!data?.referral_code) return;
    navigator.clipboard?.writeText(data.referral_code);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const handleApply = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg(null);
    try {
      const res = await api.post("/api/v1/rewards/referral/apply/", { code: applyCode.trim() });
      if (res.success) {
        setMsg({ type: "success", text: "Referral code applied! Reward credits once qualified." });
        setApplyCode("");
        load();
      } else {
        setMsg({ type: "warn", text: res.error?.message || "Could not apply referral code." });
      }
    } catch {
      setMsg({ type: "error", text: "Backend unreachable or login required." });
    }
  };

  const handleWithdraw = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg(null);
    try {
      const res = await api.post("/api/v1/rewards/referral/withdraw/", {
        amount_inr: amount,
        method,
        destination,
      });
      if (res.success) {
        setMsg({ type: "success", text: "Withdrawal requested! Amount held safely in ledger pending admin payout approval." });
        setAmount("");
        setDestination("");
        load();
      } else {
        setMsg({ type: "warn", text: res.error?.message || "Withdrawal failed." });
      }
    } catch {
      setMsg({ type: "error", text: "Backend unreachable or login required." });
    }
  };

  const rewardPerRef = data?.config?.reward_per_referral_inr ?? "1000.00";
  const dailyCap = data?.config?.daily_earning_cap_inr ?? "1000.00";
  const minW = data?.config?.min_withdrawal_inr ?? "100.00";
  const balance = data?.wallet?.balance_inr ?? "0.00";
  const todayEarned = data?.wallet?.today_earned_inr ?? "0.00";

  return (
    <div className="sv-fade-in sv-grid" style={{ gap: 20 }}>
      {/* Hero Wallet Card */}
      <div style={{ background: "var(--sv-gradient-wallet)", color: "#FFF", borderRadius: "var(--sv-radius-xl)", padding: "30px 28px", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 20 }}>
        <div>
          <span className="sv-badge" style={{ background: "rgba(94,234,212,0.18)", color: "#5EEAD4", marginBottom: 10 }}>
            <IconTrophy size={13} /> Transactional Ledger Wallet
          </span>
          <h2 style={{ fontSize: 28, color: "#FFFFFF", marginBottom: 6 }}>Refer &amp; Earn ₹{rewardPerRef}</h2>
          <p style={{ margin: 0, color: "#CBD5E1", fontSize: 14 }}>
            Daily earning cap: <strong>₹{dailyCap}/day</strong> • Minimum withdrawal: <strong>₹{minW}</strong> • Atomic double-spend protection.
          </p>
        </div>
        <div style={{ background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.16)", borderRadius: 16, padding: "16px 20px", minWidth: 240 }}>
          <div style={{ fontSize: 11.5, color: "#94A3B8", textTransform: "uppercase", letterSpacing: "0.05em" }}>Your Referral Code</div>
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 10, marginTop: 6 }}>
            <span style={{ fontFamily: "monospace", fontSize: 20, fontWeight: 800, color: "#5EEAD4" }}>
              {loading ? "Loading..." : data?.referral_code || "LOGIN-REQ"}
            </span>
            <button className="sv-btn sv-btn-teal sv-btn-sm" onClick={copyCode} disabled={!data?.referral_code}>
              {copied ? <><IconCheck size={14} /> Copied</> : <><IconCopy size={14} /> Copy</>}
            </button>
          </div>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="sv-grid-3">
        <StatCard label="Wallet Balance" value={`₹${balance}`} sub="Available for withdrawal" icon={<IconWallet size={18} />} accent="teal" />
        <StatCard label="Earned Today" value={`₹${todayEarned}`} sub={`Cap: ₹${dailyCap}/day`} icon={<IconTrophy size={18} />} accent="primary" />
        <StatCard label="Remaining Today" value={`₹${data?.wallet?.daily_remaining_inr ?? dailyCap}`} sub="Resets daily at midnight" icon={<IconCheck size={18} />} accent="blue" />
      </div>

      {msg && <div className={`sv-alert sv-alert-${msg.type}`}>{msg.text}</div>}

      {/* Actions */}
      <div className="sv-grid-2">
        <div className="sv-card">
          <SectionHeader title="Apply Referral Code" subtitle="Enter a friend's code before qualification" />
          <form onSubmit={handleApply} className="sv-grid" style={{ gap: 12 }}>
            <div>
              <label className="sv-label">Referral Code</label>
              <input className="sv-input" value={applyCode} onChange={(e) => setApplyCode(e.target.value)} placeholder="SV-XXXXXX" required />
            </div>
            <button className="sv-btn sv-btn-primary" type="submit">Apply Code</button>
          </form>
        </div>

        <div className="sv-card">
          <SectionHeader title="Withdraw from Wallet" subtitle="Instant atomic ledger hold • Auto-refund if rejected" />
          <form onSubmit={handleWithdraw} className="sv-grid" style={{ gap: 12 }}>
            <div className="sv-grid-2" style={{ gap: 10 }}>
              <div>
                <label className="sv-label">Amount (₹)</label>
                <input className="sv-input" type="number" min={minW} step="0.01" value={amount} onChange={(e) => setAmount(e.target.value)} placeholder={`Min ₹${minW}`} required />
              </div>
              <div>
                <label className="sv-label">Method</label>
                <select className="sv-select" value={method} onChange={(e) => setMethod(e.target.value as "UPI" | "BANK")}>
                  <option value="UPI">UPI ID</option>
                  <option value="BANK">Bank Account</option>
                </select>
              </div>
            </div>
            <div>
              <label className="sv-label">{method === "UPI" ? "UPI ID" : "Account No. / IFSC"}</label>
              <input className="sv-input" value={destination} onChange={(e) => setDestination(e.target.value)} placeholder={method === "UPI" ? "name@upi" : "Account Number / IFSC"} required />
            </div>
            <button className="sv-btn sv-btn-teal" type="submit">Request Withdrawal</button>
          </form>
        </div>
      </div>

      {/* Tables */}
      <div className="sv-grid-2">
        <div className="sv-card">
          <SectionHeader title="Referral History" />
          {data?.referrals?.length ? (
            <div className="sv-table-wrap">
              <table className="sv-table">
                <thead><tr><th>User</th><th>Reward</th><th>Status</th></tr></thead>
                <tbody>
                  {data.referrals.map((r) => (
                    <tr key={r.id}>
                      <td>{r.referred_email || "Invited user"}</td>
                      <td>₹{r.reward_amount_inr}</td>
                      <td><span className={`sv-badge ${r.status === "REWARDED" ? "sv-badge-success" : "sv-badge-amber"}`}>{r.status}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <EmptyState title="No referrals yet" description="Share your referral code to earn ₹1,000 per qualified referral." />
          )}
        </div>

        <div className="sv-card">
          <SectionHeader title="Withdrawal History" />
          {data?.withdrawals?.length ? (
            <div className="sv-table-wrap">
              <table className="sv-table">
                <thead><tr><th>Amount</th><th>Method</th><th>Status</th></tr></thead>
                <tbody>
                  {data.withdrawals.map((w) => (
                    <tr key={w.id}>
                      <td>₹{w.amount_inr}</td>
                      <td>{w.method}</td>
                      <td><span className={`sv-badge ${w.status === "PAID" ? "sv-badge-success" : w.status === "REJECTED" ? "sv-badge-danger" : "sv-badge-amber"}`}>{w.status}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <EmptyState title="No withdrawals yet" description="When you request a UPI or Bank payout, its live status appears here." />
          )}
        </div>
      </div>
    </div>
  );
};
