import { useEffect, useId, useState } from "react";

const ACTIVITIES = [
  { name: "wave", ms: 2400 },
  { name: "bounce", ms: 1500 },
  { name: "jump", ms: 900 },
  { name: "wiggle", ms: 1800 },
  { name: "heartbeat", ms: 2400 },
  { name: "check", ms: 2400 },
  { name: "spin", ms: 1000 },
];
const HEART = "M50 88 C20 66 8 48 8 32 C8 18 19 8 32 8 C40 8 46 12 50 19 C54 12 60 8 68 8 C81 8 92 18 92 32 C92 48 80 66 50 88 Z";

export default function HeartDoc({ size = 72, className = "" }) {
  const uid = "hd" + useId().replace(/[^a-zA-Z0-9]/g, "");
  const [activity, setActivity] = useState(ACTIVITIES[0]);

useEffect(() => {
  const timer = setTimeout(() => {
    setActivity((prev) => {
      const others = ACTIVITIES.filter((a) => a.name !== prev.name);
      return others[Math.floor(Math.random() * others.length)];
    });
  }, activity.ms);

  return () => clearTimeout(timer);
}, [activity]);

  return (
    <svg
      className={`heartdoc is-${activity.name} ${className}`}
      viewBox="0 0 130 130"
      width={size}
      height={size}
      aria-hidden="true"
    >
      <defs>
        <clipPath id={`${uid}-clip`}>
          <path transform="translate(10 8)" d={HEART} />
        </clipPath>
        <radialGradient id={`${uid}-shine`} cx="35%" cy="30%" r="75%">
          <stop offset="0" stopColor="#ff6b6b" />
          <stop offset="1" stopColor="#d81f2e" />
        </radialGradient>
      </defs>

      {/* shadow, legs, shoes (stay on the ground) */}
      <ellipse cx="60" cy="122" rx="30" ry="4" fill="#000" opacity="0.35" />
      <g className="hd-legs">
        <rect x="47" y="90" width="9" height="20" rx="3" fill="#f4f7f7" />
        <rect x="64" y="90" width="9" height="20" rx="3" fill="#f4f7f7" />
      </g>
      <ellipse cx="50" cy="112" rx="9" ry="5" fill="#e23b4a" />
      <ellipse cx="70" cy="112" rx="9" ry="5" fill="#e23b4a" />
      <rect x="42" y="113" width="17" height="3" rx="1.5" fill="#fff" />
      <rect x="62" y="113" width="17" height="3" rx="1.5" fill="#fff" />

      <g className="hd-body">
        {/* heart + coat */}
        <path className="hd-heart" transform="translate(10 8)" d={HEART} fill={`url(#${uid}-shine)`} />
        <g clipPath={`url(#${uid}-clip)`}>
          <rect x="0" y="70" width="130" height="40" fill="#f4f7f7" />
          <polygon points="50,70 60,84 70,70" fill="#d81f2e" />
          <line x1="60" y1="84" x2="60" y2="100" stroke="#cfd8d7" strokeWidth="1.5" />
        </g>
        <ellipse cx="38" cy="30" rx="9" ry="5" fill="#fff" opacity="0.35" transform="rotate(-30 38 30)" />

        {/* head mirror */}
        <path d="M30 24 Q60 6 90 24" stroke="#2b3a44" strokeWidth="3.5" fill="none" strokeLinecap="round" />
        <circle cx="60" cy="13" r="9" fill="#e7efee" stroke="#2b3a44" strokeWidth="2" />
        <path d="M60 4 A9 9 0 0 1 60 22 Z" fill="#b7c4c3" />

        {/* face */}
        <g className="hd-brows">
          <path d="M40 34 Q45 31 50 34" stroke="#3a0a10" strokeWidth="2" fill="none" strokeLinecap="round" />
          <path d="M70 34 Q75 31 80 34" stroke="#3a0a10" strokeWidth="2" fill="none" strokeLinecap="round" />
        </g>
        <g className="hd-eyes">
          <ellipse cx="46" cy="45" rx="6" ry="7.5" fill="#fff" />
          <ellipse cx="74" cy="45" rx="6" ry="7.5" fill="#fff" />
          <g className="hd-pupils">
            <circle cx="47" cy="46" r="4.2" fill="#1a2322" />
            <circle cx="75" cy="46" r="4.2" fill="#1a2322" />
            <circle cx="48.5" cy="44" r="1.5" fill="#fff" />
            <circle cx="76.5" cy="44" r="1.5" fill="#fff" />
          </g>
        </g>
        <circle cx="38" cy="56" r="3.5" fill="#ff9aa9" opacity="0.7" />
        <circle cx="82" cy="56" r="3.5" fill="#ff9aa9" opacity="0.7" />
        <path className="hd-smile" d="M53 57 Q60 64 67 57" stroke="#3a0a10" strokeWidth="2.5" fill="none" strokeLinecap="round" />
        <g className="hd-mouth-open">
          <ellipse cx="60" cy="59" rx="5" ry="5.5" fill="#5a0d16" />
          <ellipse cx="60" cy="61.5" rx="3" ry="2" fill="#ff8a95" />
        </g>

        {/* stethoscope around the neck */}
        <path d="M50 70 Q60 80 70 70" stroke="#1f8a9e" strokeWidth="3" fill="none" strokeLinecap="round" />
        <path className="hd-tube" d="M52 73 C40 86 22 76 14 36" stroke="#1f8a9e" strokeWidth="3" fill="none" strokeLinecap="round" />

        {/* left arm with stethoscope chest piece */}
        <g className="hd-arm-left">
          <path d="M26 62 Q14 60 14 46" stroke="#f4f7f7" strokeWidth="8" fill="none" strokeLinecap="round" />
          <circle cx="14" cy="44" r="5.5" fill="#fff" stroke="#cfd8d7" />
          <circle cx="14" cy="32" r="8" fill="#cfd8d7" stroke="#2b3a44" strokeWidth="2" />
          <circle cx="14" cy="32" r="4.5" fill="#eef3f3" />
        </g>

        {/* right arm with medical bag */}
        <path d="M94 62 Q104 66 104 80" stroke="#f4f7f7" strokeWidth="8" fill="none" strokeLinecap="round" />
        <g className="hd-bag">
          <path d="M98 86 Q104 78 110 86" stroke="#14606e" strokeWidth="3" fill="none" />
          <rect x="92" y="85" width="24" height="18" rx="3" fill="#1f8a9e" />
          <rect x="102" y="88" width="4" height="12" fill="#fff" />
          <rect x="98" y="92" width="12" height="4" fill="#fff" />
          <circle cx="104" cy="82" r="5" fill="#fff" stroke="#cfd8d7" />
        </g>
      </g>

      {/* speech bubble (talking / explaining) */}
      <g className="hd-bubble">
        <rect x="84" y="2" width="34" height="20" rx="8" fill="#fff" />
        <path d="M90 20 L86 28 L96 21 Z" fill="#fff" />
        <text x="101" y="16" fontSize="12" fontFamily="Arial, sans-serif" fontWeight="700" textAnchor="middle" fill="#1f8a9e">
          {activity === "explaining" ? "i" : "···"}
        </text>
      </g>
    </svg>
  );
}