import { useEffect, useState } from "react";
import { apiGet, apiPost } from "../api";

const SECTIONS = [["history", "History"],
    ["physical_examination", "Physical examination"],
    ["diagnostic_studies", "Diagnostic studies"],
    ["treatment", "Treatment"],
    ["medications", "Medications during stay"],
    ["surgical_intervention", "Surgical intervention"],
    ["post_operative_care", "Post-operative care"],
    ["hospital_course", "Hospital course"],
    ["discharge_medications", "Discharge medications"],
    ["discharge_instructions", "Discharge instructions"],
    ["follow_up", "Follow-up"],
    ["prognosis", "Prognosis"],
    ["discharge_summary", "Summary"],
    ["other_sections", "Other notes"],];

function DocumentPanel({id, onClose}){
    const [doc, setDoc] = useState(null);
    const [error, setError] = useState(null);
    const [shareLink, setShareLink] = useState(null);
    const [sharing, setSharing] = useState(false);
    const [shareError, setShareError] = useState(null);
    const [copied, setCopied] = useState(false);

    useEffect(() => {
        let ignore = false;
        setDoc(null);
        setError(null);
        setShareLink(null);
        setShareError(null);
        setCopied(false);


        apiGet(`/summaries/${id}`)
            .then((data) => {
                if (!ignore) setDoc(data);
            })
            .catch((err) => {
                if (!ignore) setError(err.message)
            });
        return () => {
            ignore = true;
        };
    }, [id  ]);

    useEffect(() =>{
        function handleKey(e){
            if (e.key == "Escape") onClose();
        }
        window.addEventListener("keydown",handleKey)
        return () =>window.removeEventListener("keydown",handleKey)
    }, [onClose]);


        async function handleShare() {
        setSharing(true);
        setShareError(null);
        setCopied(false);
        try {
            const data = await apiPost(`/summaries/${id}/share`);
            setShareLink(data);
        } catch (err) {
            setShareError(err.message);
        } finally {
            setSharing(false);
        }
    }

    async function handleCopy() {
        try {
            await navigator.clipboard.writeText(shareLink.url);
            setCopied(true);
        } catch {
            setShareError("Could not copy. Select the link and copy it manually.");
        }
    }

    return(
        <>
        <div className="doc-backdrop" onClick={onClose} />
        <aside className="doc-panel" aria-label="Discharge summary">
            <div className="doc-header">
                <div>
                    <p className="doc-eyebrow"> Discharge Summary</p>
                    <h2 className="doc-title">Record {id}</h2>
                </div>
                <button className="btn" onClick={onClose} aria-label="Close">X</button>
            </div>

                {error && <p className="doc-message">Error: {error}</p>}
                {!doc && !error && <p className="doc-message">Loading Document...</p>}

                {doc && (
                    <>
                        <dl className="doc-meta">
                            <div>
                                <dt>Specialty</dt>
                                <dd>{doc.specialty ?? "-"}</dd>
                            </div>
                            <div>
                                <dt>Condition</dt>
                                <dd>{doc.condition_name ?? "-"}</dd>
                            </div>
                            <div className="span-2">
                                <dt>Discharge Diagnosis</dt>
                                <dd>{doc.discharge_diagnosis ?? <span className="tag-warning">Not recorded</span>}</dd>
                            </div>
                        </dl>

                        <div className="share-box">
                            {!shareLink ? (
                                <>
                                    <p className="share-text">
                                        Give the patient a private link to this summary. It works for 30 days.
                                    </p>
                                    <button className="btn btn-primary" onClick={handleShare} disabled={sharing}>
                                        {sharing ? "Creating link…" : "Share with patient"}
                                    </button>
                                </>
                            ) : (
                                <>
                                    <label htmlFor="share-url" className="field-label">Patient link</label>
                                    <div className="share-row">
                                        <input
                                            id="share-url"
                                            readOnly
                                            value={shareLink.url}
                                            onFocus={(e) => e.target.select()}
                                        />
                                        <button className="btn btn-primary" onClick={handleCopy}>
                                            {copied ? "Copied ✓" : "Copy"}
                                        </button>
                                    </div>
                                    <p className="share-text">
                                        Expires{" "}
                                        {new Date(shareLink.expires_at).toLocaleDateString(undefined, {
                                            day: "numeric",
                                            month: "long",
                                            year: "numeric",
                                        })}
                                        . This link is shown only once. Send it only to the patient.
                                    </p>
                                </>
                            )}
                            {shareError && <p className="share-error">{shareError}</p>}
                        </div>

                        <div className="doc-body">
                            {SECTIONS.filter(([key]) => doc[key]).map(([key, label]) => (
                                <section key = {key} className="doc-section">
                                    <h3>{label}</h3>
                                    <p>{doc[key]}</p>
                                </section>
                            ))}
                        </div>
                    </>
                )}
        </aside>
        </>
    )
}

export default DocumentPanel;