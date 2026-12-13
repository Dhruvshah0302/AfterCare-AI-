import { useEffect, useState } from "react";

const SECOND = 1000;
const MINUTE = 60 * SECOND;
const HOUR = 60 * MINUTE;
const DAY = 24 * HOUR;

function pad(n) {
  return String(n).padStart(2, "0");
}

function splitTime(ms) {
  const safe = Math.max(ms, 0);
  return {
    days: Math.floor(safe / DAY),
    hours: Math.floor((safe % DAY) / HOUR),
    minutes: Math.floor((safe % HOUR) / MINUTE),
    seconds: Math.floor((safe % MINUTE) / SECOND),
  };
}

export default function LinkCountdown({ expiresAt }) {
  const [now, setNow] = useState(() => Date.now());

  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), SECOND);
    return () => clearInterval(id);
  }, []);

  const remaining = new Date(expiresAt).getTime() - now;

  if (remaining <= 0) {
    return <div className="link-expiry is-expired">Link expired</div>;
  }

  const { days, hours, minutes, seconds } = splitTime(remaining);
  const soon = remaining < 3 * DAY;

   return (
    <div
      className={`link-expiry${soon ? " is-soon" : ""}`}
      aria-label={`${days} days ${hours} hours ${minutes} minutes remaining`}
      title={`Valid until ${new Date(expiresAt).toLocaleString()}`}
    >
      <span className="expiry-time">
        {pad(days)}:{pad(hours)}:{pad(minutes)}:{pad(seconds)}
      </span>
      <span className="expiry-label">remaining</span>
    </div>
  );
}