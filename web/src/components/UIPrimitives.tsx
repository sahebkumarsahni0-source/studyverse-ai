import React from "react";

export const StatCard: React.FC<{
  label: string;
  value: string | number;
  sub?: string;
  icon: React.ReactNode;
  accent?: "primary" | "teal" | "blue" | "amber" | "danger";
}> = ({ label, value, sub, icon, accent = "primary" }) => {
  const palette: Record<string, { bg: string; fg: string }> = {
    primary: { bg: "var(--sv-primary-soft)", fg: "var(--sv-primary)" },
    teal: { bg: "var(--sv-teal-soft)", fg: "var(--sv-teal)" },
    blue: { bg: "rgba(37,99,235,0.12)", fg: "var(--sv-blue)" },
    amber: { bg: "var(--sv-amber-soft)", fg: "var(--sv-amber)" },
    danger: { bg: "var(--sv-danger-soft)", fg: "var(--sv-danger)" },
  };
  const c = palette[accent];
  return (
    <div className="sv-kpi sv-card-hover">
      <div className="sv-kpi-top">
        <span>{label}</span>
        <span className="sv-kpi-icon" style={{ background: c.bg, color: c.fg }}>{icon}</span>
      </div>
      <div className="sv-kpi-val">{value}</div>
      {sub && <div className="sv-kpi-sub">{sub}</div>}
    </div>
  );
};

export const SkeletonBlock: React.FC<{ height?: number; width?: string | number }> = ({ height = 18, width = "100%" }) => (
  <div className="sv-skeleton" style={{ height, width }} />
);

export const EmptyState: React.FC<{
  title: string;
  description: string;
  action?: React.ReactNode;
  icon?: React.ReactNode;
}> = ({ title, description, action, icon }) => (
  <div className="sv-state-box">
    {icon && (
      <div style={{ width: 48, height: 48, borderRadius: 14, background: "var(--sv-primary-soft)", color: "var(--sv-primary)", display: "inline-flex", alignItems: "center", justifyContent: "center", marginBottom: 12 }}>
        {icon}
      </div>
    )}
    <h4 style={{ fontSize: 16, marginBottom: 6 }}>{title}</h4>
    <p style={{ margin: "0 auto 14px", maxWidth: 420, fontSize: 13.5, color: "var(--sv-text-muted)" }}>{description}</p>
    {action}
  </div>
);

export const ProgressRing: React.FC<{ percent: number; size?: number; stroke?: number; label?: string; color?: string }> = ({
  percent,
  size = 112,
  stroke = 10,
  label,
  color = "#6D28D9",
}) => {
  const clamped = Math.max(0, Math.min(100, percent));
  const r = (size - stroke) / 2;
  const circ = 2 * Math.PI * r;
  const offset = circ - (clamped / 100) * circ;
  return (
    <div style={{ position: "relative", width: size, height: size, display: "inline-flex", alignItems: "center", justifyContent: "center" }}>
      <svg width={size} height={size} style={{ transform: "rotate(-90deg)" }}>
        <circle cx={size / 2} cy={size / 2} r={r} stroke="var(--sv-border)" strokeWidth={stroke} fill="none" />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          stroke={color}
          strokeWidth={stroke}
          fill="none"
          strokeDasharray={circ}
          strokeDashoffset={offset}
          strokeLinecap="round"
          style={{ transition: "stroke-dashoffset 0.55s ease" }}
        />
      </svg>
      <div style={{ position: "absolute", textAlign: "center" }}>
        <div style={{ fontFamily: "var(--sv-font-display)", fontSize: Math.round(size * 0.2), fontWeight: 800 }}>{Math.round(clamped)}%</div>
        {label && <div style={{ fontSize: 11, color: "var(--sv-text-muted)" }}>{label}</div>}
      </div>
    </div>
  );
};

export const MiniBarChart: React.FC<{ items: Array<{ label: string; value: number; color?: string }> }> = ({ items }) => (
  <div style={{ display: "flex", alignItems: "flex-end", gap: 12, height: 140, paddingTop: 12 }}>
    {items.map((it) => {
      const h = Math.max(8, Math.min(100, it.value));
      return (
        <div key={it.label} style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", gap: 6, height: "100%", justifyContent: "flex-end" }}>
          <span style={{ fontSize: 11, fontWeight: 700, color: "var(--sv-text-secondary)" }}>{Math.round(it.value)}%</span>
          <div style={{ width: "100%", maxWidth: 38, height: `${h}%`, borderRadius: "8px 8px 4px 4px", background: it.color || "var(--sv-gradient-brand)", transition: "height 0.45s ease" }} />
          <span style={{ fontSize: 11, color: "var(--sv-text-muted)", textAlign: "center", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis", maxWidth: "100%" }}>{it.label}</span>
        </div>
      );
    })}
  </div>
);

export const SectionHeader: React.FC<{
  title: string;
  subtitle?: string;
  badge?: string;
  action?: React.ReactNode;
}> = ({ title, subtitle, badge, action }) => (
  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: 12, marginBottom: 18 }}>
    <div>
      {badge && <span className="sv-badge sv-badge-primary" style={{ marginBottom: 8 }}>{badge}</span>}
      <h2 style={{ fontSize: 22, fontWeight: 800 }}>{title}</h2>
      {subtitle && <p style={{ margin: "4px 0 0", fontSize: 13.5, color: "var(--sv-text-muted)" }}>{subtitle}</p>}
    </div>
    {action}
  </div>
);
