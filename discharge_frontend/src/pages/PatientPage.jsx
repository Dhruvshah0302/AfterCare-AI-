import { useEffect, useState } from "react";
import { useParams } from "react-router";
import { apiGet } from "../api";
import ChatBox from "../components/ChatBox";
import LinkCountdown from "../components/LinkCountdown";
import SectionNav, { SectionList } from "../components/SectionNav";

const PATIENT_SECTIONS = [
  { key: "discharge_summary", title: "Summary" },
  { key: "discharge_diagnosis", title: "Why you were in hospital" },
  { key: "discharge_instructions", title: "What to do at home" },
  { key: "discharge_medications", title: "Your medicines" },
  { key: "follow_up", title: "Your follow-up" },
  { key: "post_operative_care", title: "Caring for yourself after surgery" },
  { key: "prognosis", title: "What to expect" },
  { key: "hospital_course", title: "Your stay in hospital" },
  { key: "surgical_intervention", title: "Your operation" },
  { key: "treatment", title: "Treatment you received" },
  { key: "medications", title: "Medicines given in hospital" },
  { key: "diagnostic_studies", title: "Tests and results" },
  { key: "history", title: "Your medical history" },
  { key: "physical_examination", title: "Examination findings" },
];

export default function PatientPage() {
  const { token } = useParams();
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let ignore = false;
    setLoading(true);
    setError(null);

    apiGet(`/patient/${token}`)
      .then((result) => {
        if (!ignore) setData(result);
      })
      .catch((err) => {
        if (!ignore) setError(err);
      })
      .finally(() => {
        if (!ignore) setLoading(false);
      });

    return () => {
      ignore = true;
    };
  }, [token]);

  if (loading) return <p>Loading your summary…</p>;
  if (error) return <p>Error {error.status}: {error.message}</p>;
  
  
  const doc = data.document;
  const visibleSections = PATIENT_SECTIONS.filter((s) => doc[s.key]);
  const expiry = new Date(data.expires_at).toLocaleDateString(undefined, {
    day: "numeric",
    month: "long",
    year: "numeric",
  });

  return (
    <>
      <header className="app-header">
        <SectionNav sections={visibleSections} />
        <div className="logo" aria-hidden="true">+</div>
        <h1 className="app-title">Your discharge summary</h1>
        <LinkCountdown expiresAt={data.expires_at} />
      </header>

      <div className="patient-layout">
        <aside className="section-sidebar" aria-label="Sections of your summary">
          <p className="sidebar-title">Jump to</p>
          <SectionList sections={visibleSections} />
        </aside>

        <main className="page patient-page">
          <section className="patient-intro">
            <h2 className="patient-condition">
              <span className="condition-specialty">{doc.specialty}</span>
              <span className="condition-divider" aria-hidden="true">|</span>
              <span>{doc.condition_name}</span>
            </h2>
            <p className="patient-expiry">This link works until {expiry}.</p>
          </section>

          {visibleSections.map((s) => (
            <section key={s.key} id={`sec-${s.key}`} tabIndex={-1} className="patient-section">
              <h3>{s.title}</h3>
              <p>{doc[s.key]}</p>
            </section>
          ))}

          <ChatBox token={token} />
        </main>
      </div>
    </>
  );
}