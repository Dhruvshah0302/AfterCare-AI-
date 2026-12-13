import { useEffect, useState } from "react";

function scrollToSection(key) {
  const el = document.getElementById(`sec-${key}`);
  if (!el) return;
  el.scrollIntoView({ behavior: "smooth", block: "start" });
  el.focus({ preventScroll: true });
}

function useActiveSection(sections) {
  const [activeKey, setActiveKey] = useState(sections[0]?.key ?? null);
  const keyList = sections.map((s) => s.key).join(",");

  useEffect(() => {
    const elements = keyList
      .split(",")
      .map((key) => document.getElementById(`sec-${key}`))
      .filter(Boolean);
    if (elements.length === 0) return;

    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible.length > 0) {
          setActiveKey(visible[0].target.id.replace("sec-", ""));
        }
      },
      { rootMargin: "-20% 0px -70% 0px" }
    );

    elements.forEach((el) => observer.observe(el));
    return () => observer.disconnect();
  }, [keyList]);

  return [activeKey, setActiveKey];
}

export function SectionList({ sections, onPick }) {
  const [activeKey, setActiveKey] = useActiveSection(sections);

  return (
    <ul className="section-list">
      {sections.map((s) => {
        const isActive = s.key === activeKey;
        return (
          <li key={s.key}>
            <button
              className={isActive ? "is-active" : ""}
              aria-current={isActive ? "true" : undefined}
              onClick={() => {
                setActiveKey(s.key);
                onPick?.();
                scrollToSection(s.key);
              }}
            >
              {s.title}
            </button>
          </li>
        );
      })}
    </ul>
  );
}

export default function SectionNav({ sections }) {
  const [open, setOpen] = useState(false);

  useEffect(() => {
    if (!open) return;
    function onKey(e) {
      if (e.key === "Escape") setOpen(false);
    }
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [open]);

  return (
    <>
      <button className="btn nav-toggle" onClick={() => setOpen(true)} aria-expanded={open}>
        ☰ Sections
      </button>

      {open && (
        <>
          <div className="drawer-backdrop" onClick={() => setOpen(false)} />
          <nav className="section-drawer" aria-label="Sections of your summary">
            <div className="drawer-header">
              <h2>Jump to</h2>
              <button className="chat-close" onClick={() => setOpen(false)} aria-label="Close sections">×</button>
            </div>
            <SectionList sections={sections} onPick={() => setOpen(false)} />
          </nav>
        </>
      )}
    </>
  );
}