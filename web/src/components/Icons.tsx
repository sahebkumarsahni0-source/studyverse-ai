import React from "react";

interface IconProps {
  size?: number;
  className?: string;
}

const base = (size: number) => ({
  width: size,
  height: size,
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  strokeWidth: 2,
  strokeLinecap: "round" as const,
  strokeLinejoin: "round" as const,
});

export const BrandLogoMark: React.FC<{ size?: number }> = ({ size = 34 }) => (
  <svg width={size} height={size} viewBox="0 0 40 40" fill="none" aria-hidden="true">
    <defs>
      <linearGradient id="svGrad" x1="0" y1="0" x2="40" y2="40" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stopColor="#2563EB" />
        <stop offset="55%" stopColor="#6D28D9" />
        <stop offset="100%" stopColor="#14B8A6" />
      </linearGradient>
    </defs>
    <rect width="40" height="40" rx="11" fill="url(#svGrad)" />
    <path d="M20 9L31 15L20 21L9 15L20 9Z" fill="white" fillOpacity="0.95" />
    <path d="M13 18.5V24.5C13 24.5 16 28 20 28C24 28 27 24.5 27 24.5V18.5" stroke="white" strokeWidth="2.2" strokeLinecap="round" />
    <circle cx="31" cy="24" r="2.2" fill="#5EEAD4" />
  </svg>
);

export const IconHome: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><path d="M3 10.5L12 3l9 7.5" /><path d="M5 9.5V20h14V9.5" /></svg>
);
export const IconSparkles: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9L12 3z" /><path d="M19 3v4M21 5h-4" /></svg>
);
export const IconBook: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" /><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" /></svg>
);
export const IconClipboard: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><rect x="8" y="2" width="8" height="4" rx="1" /><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2" /><path d="M9 12l2 2 4-4" /></svg>
);
export const IconWallet: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><path d="M21 12V7H5a2 2 0 0 1 0-4h14v4" /><path d="M3 5v14a2 2 0 0 0 2 2h16v-5" /><path d="M18 12a2 2 0 0 0 0 4h4v-4h-4z" /></svg>
);
export const IconShield: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><path d="M12 2l8 4v6c0 5-3.5 9.5-8 10-4.5-.5-8-5-8-10V6l8-4z" /></svg>
);
export const IconSun: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><circle cx="12" cy="12" r="4" /><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41" /></svg>
);
export const IconMoon: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z" /></svg>
);
export const IconMenu: React.FC<IconProps> = ({ size = 20 }) => (
  <svg {...base(size)}><line x1="3" y1="6" x2="21" y2="6" /><line x1="3" y1="12" x2="21" y2="12" /><line x1="3" y1="18" x2="21" y2="18" /></svg>
);
export const IconClose: React.FC<IconProps> = ({ size = 20 }) => (
  <svg {...base(size)}><line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" /></svg>
);
export const IconSend: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><line x1="22" y1="2" x2="11" y2="13" /><polygon points="22 2 15 22 11 13 2 9 22 2" /></svg>
);
export const IconMic: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><rect x="9" y="2" width="6" height="11" rx="3" /><path d="M5 10v1a7 7 0 0 0 14 0v-1" /><line x1="12" y1="18" x2="12" y2="22" /></svg>
);
export const IconPaperclip: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48" /></svg>
);
export const IconVolume: React.FC<IconProps> = ({ size = 16 }) => (
  <svg {...base(size)}><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" /><path d="M15.54 8.46a5 5 0 0 1 0 7.07" /><path d="M19.07 4.93a10 10 0 0 1 0 14.14" /></svg>
);
export const IconChart: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><line x1="18" y1="20" x2="18" y2="10" /><line x1="12" y1="20" x2="12" y2="4" /><line x1="6" y1="20" x2="6" y2="14" /></svg>
);
export const IconCalendar: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><rect x="3" y="4" width="18" height="18" rx="2" /><line x1="16" y1="2" x2="16" y2="6" /><line x1="8" y1="2" x2="8" y2="6" /><line x1="3" y1="10" x2="21" y2="10" /></svg>
);
export const IconBell: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" /><path d="M13.73 21a2 2 0 0 1-3.46 0" /></svg>
);
export const IconUsers: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" /><circle cx="9" cy="7" r="4" /><path d="M23 21v-2a4 4 0 0 0-3-3.87" /><path d="M16 3.13a4 4 0 0 1 0 7.75" /></svg>
);
export const IconSettings: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><circle cx="12" cy="12" r="3" /><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.604.852.997 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z" /></svg>
);
export const IconKey: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><path d="M21 2l-2 2m-7.61 7.61a5.5 5.5 0 1 1-7.778 7.778 5.5 5.5 0 0 1 7.777-7.777zm0 0L15.5 7.5m0 0l3 3L22 7l-3-3m-3.5 3.5L19 4" /></svg>
);
export const IconDatabase: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><ellipse cx="12" cy="5" rx="9" ry="3" /><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3" /><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5" /></svg>
);
export const IconFileText: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><polyline points="14 2 14 8 20 8" /><line x1="16" y1="13" x2="8" y2="13" /><line x1="16" y1="17" x2="8" y2="17" /></svg>
);
export const IconSearch: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><circle cx="11" cy="11" r="8" /><line x1="21" y1="21" x2="16.65" y2="16.65" /></svg>
);
export const IconCheck: React.FC<IconProps> = ({ size = 16 }) => (
  <svg {...base(size)}><polyline points="20 6 9 17 4 12" /></svg>
);
export const IconCopy: React.FC<IconProps> = ({ size = 16 }) => (
  <svg {...base(size)}><rect x="9" y="9" width="13" height="13" rx="2" /><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" /></svg>
);
export const IconClock: React.FC<IconProps> = ({ size = 16 }) => (
  <svg {...base(size)}><circle cx="12" cy="12" r="10" /><polyline points="12 6 12 12 16 14" /></svg>
);
export const IconFlame: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z" /></svg>
);
export const IconTrophy: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6" /><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18" /><path d="M4 22h16" /><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22" /><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22" /><path d="M18 2H6v7a6 6 0 0 0 12 0V2z" /></svg>
);
export const IconPlay: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><polygon points="5 3 19 12 5 21 5 3" /></svg>
);
export const IconGlobe: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><circle cx="12" cy="12" r="10" /><line x1="2" y1="12" x2="22" y2="12" /><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z" /></svg>
);
export const IconCreditCard: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><rect x="1" y="4" width="22" height="16" rx="2" /><line x1="1" y1="10" x2="23" y2="10" /></svg>
);
export const IconArrowRight: React.FC<IconProps> = ({ size = 16 }) => (
  <svg {...base(size)}><line x1="5" y1="12" x2="19" y2="12" /><polyline points="12 5 19 12 12 19" /></svg>
);
export const IconZap: React.FC<IconProps> = ({ size = 18 }) => (
  <svg {...base(size)}><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" /></svg>
);

export const HeroIllustration: React.FC = () => (
  <svg viewBox="0 0 520 390" fill="none" style={{ width: "100%", height: "auto", maxWidth: 520 }} aria-label="STUDYVERSE AI Learning Studio">
    <defs>
      <linearGradient id="hCard" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stopColor="#0F172A" />
        <stop offset="100%" stopColor="#1E1B4B" />
      </linearGradient>
      <linearGradient id="hGlow" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stopColor="#3B82F6" />
        <stop offset="50%" stopColor="#8B5CF6" />
        <stop offset="100%" stopColor="#14B8A6" />
      </linearGradient>
    </defs>
    {/* Ambient Orbs */}
    <circle cx="430" cy="70" r="64" fill="#7C3AED" fillOpacity="0.22" />
    <circle cx="95" cy="315" r="54" fill="#14B8A6" fillOpacity="0.20" />
    {/* Main AI Teacher Window */}
    <rect x="44" y="42" width="420" height="296" rx="22" fill="url(#hCard)" stroke="rgba(148,163,184,0.28)" strokeWidth="1.5" />
    <circle cx="72" cy="68" r="5.5" fill="#F87171" />
    <circle cx="90" cy="68" r="5.5" fill="#FBBF24" />
    <circle cx="108" cy="68" r="5.5" fill="#34D399" />
    <rect x="134" y="60" width="170" height="16" rx="8" fill="rgba(255,255,255,0.10)" />
    {/* Student bubble */}
    <rect x="168" y="102" width="268" height="46" rx="14" fill="url(#hGlow)" />
    <rect x="186" y="118" width="180" height="7" rx="3.5" fill="white" fillOpacity="0.95" />
    <rect x="186" y="131" width="110" height="6" rx="3" fill="white" fillOpacity="0.65" />
    {/* AI Teacher bubble */}
    <rect x="72" y="168" width="290" height="86" rx="14" fill="rgba(255,255,255,0.08)" stroke="rgba(139,92,246,0.45)" strokeWidth="1.2" />
    <circle cx="98" cy="194" r="13" fill="#7C3AED" />
    <path d="M98 187l1.8 4.8L105 194l-5.2 1.8L98 201l-1.8-5.2L91 194l5.2-2.2L98 187z" fill="white" />
    <rect x="122" y="185" width="190" height="7" rx="3.5" fill="#E2E8F0" />
    <rect x="122" y="199" width="218" height="6" rx="3" fill="#94A3B8" />
    <rect x="122" y="212" width="160" height="6" rx="3" fill="#94A3B8" />
    <rect x="122" y="228" width="84" height="16" rx="8" fill="rgba(20,184,166,0.22)" />
    <rect x="214" y="228" width="70" height="16" rx="8" fill="rgba(124,58,237,0.26)" />
    {/* Bottom Progress Bar */}
    <rect x="72" y="280" width="364" height="32" rx="10" fill="rgba(255,255,255,0.06)" />
    <rect x="86" y="293" width="220" height="6" rx="3" fill="rgba(255,255,255,0.18)" />
    <rect x="86" y="293" width="162" height="6" rx="3" fill="url(#hGlow)" />
    {/* Floating Badge Top Right */}
    <rect x="348" y="18" width="144" height="60" rx="14" fill="#FFFFFF" stroke="#E2E8F0" strokeWidth="1.2" />
    <circle cx="378" cy="48" r="16" fill="#CCFBF1" />
    <path d="M372 48l4 4 8-8" stroke="#0D9488" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
    <rect x="404" y="36" width="66" height="8" rx="4" fill="#0F172A" />
    <rect x="404" y="51" width="46" height="7" rx="3.5" fill="#94A3B8" />
    {/* Floating Badge Bottom Left */}
    <rect x="16" y="256" width="136" height="72" rx="14" fill="#FFFFFF" stroke="#E2E8F0" strokeWidth="1.2" />
    <rect x="34" y="274" width="64" height="7" rx="3.5" fill="#64748B" />
    <rect x="34" y="294" width="16" height="20" rx="4" fill="#CBD5E1" />
    <rect x="58" y="288" width="16" height="26" rx="4" fill="#3B82F6" />
    <rect x="82" y="280" width="16" height="34" rx="4" fill="#6D28D9" />
    <rect x="106" y="272" width="16" height="42" rx="4" fill="#14B8A6" />
  </svg>
);
