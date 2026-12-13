import { useState, useEffect } from "react";
import { apiGet } from "../api";
import DocumentPanel from "./DocumentPanel";
const LIMIT = 20;

function SummaryList(){
    const [page, setPage] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [skip, setSkip] = useState(0);
    const [specialties, setSpecialties] = useState([]);
    const [specialty, setSpecialty] = useState("");
    const [search, setSearch] = useState("");
    const [query, setQuery] = useState("");
    const [selectedId, setSelectedId] = useState(null);

        useEffect(() => {
        apiGet("/specialties")
            .then((data) => setSpecialties(data))
            .catch((err) => {
                console.error("Could not load specialties:", err);
                setSpecialties([]);
            });
    }, []);

        useEffect(() => {
        const timer = setTimeout(() => {
            setQuery(search.trim());
            setSkip(0);
        }, 400);
        return () => clearTimeout(timer);
    }, [search]);

    useEffect(() => {
        async function load() {
            setLoading(true);
            setError(null);
            try{
                const data = await apiGet("/summaries", { skip, limit: LIMIT, specialty, q: query });
                setPage(data);
            } catch(err){
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }
        load();
    }, [skip, specialty, query])



    if (loading && !page) return <p>Loading Summaries....</p>;
    if (error) return <p style={{ color: "crimson"}} >Error: {error}</p>

    const currentPage = Math.floor(skip / LIMIT + 1);
    const totalPages = Math.max(1, Math.ceil(page.total / LIMIT))
    const hasPrev = skip > 0 ;
    const hasNext = skip + LIMIT < page.total

    function handleSpecialtyChange(e) {
    setSpecialty(e.target.value);
    setSkip(0);
    }

    return (
        <div>
            <div className="toolbar">
                <div className="field field-grow">
                    <label htmlFor="search" className="field-label">Search records</label>
                    <div className="search-box">
                        <svg className="search-icon" width="18" height="18" viewBox="0 0 24 24"
                             fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
                            <circle cx="11" cy="11" r="7" />
                            <path d="m20 20-3.5-3.5" />
                        </svg>
                        <input
                            id="search"
                            type="search"
                            placeholder="Search text, e.g. thrombectomy"
                            value={search}
                            onChange={(e) => setSearch(e.target.value)}
                        />
                    </div>
                </div>

                <div className="field">
                    <label htmlFor="specialty" className="field-label">Specialty</label>
                    <select id="specialty" value={specialty} onChange={handleSpecialtyChange}>
                        <option value="">All specialties</option>
                        {specialties.map((sp) => (
                            <option key={sp.specialty} value={sp.specialty}>
                                {sp.specialty} ({sp.count})
                            </option>
                        ))}
                    </select>
                </div>
            </div>

            <h2 className="section-heading">{specialty || "All specialties"}</h2>
                <p className="result-info">
                Page {currentPage} of {totalPages} · showing {page.total === 0 ? 0 : skip + 1}–{skip + page.items.length} of {page.total}
                </p>
           
            <div style={{display: "flex", gap: "1rem", alignItems:"center", margin:"1rem 0"}}>

            </div>
                <div className="table-wrap">
                    <table className="data-table">
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Specialty</th>
                                <th>Condition</th>
                                <th>Discharge diagnosis</th>
                                <th><span className="visually-hidden">Actions</span></th>
                            </tr>
                        </thead>
                        <tbody>
                        {page.items.length === 0 && (
                            <tr>
                                <td colSpan={5} className="empty">No records match your search.</td>
                            </tr>
                        )}
                        {page.items.map((s) => (
                            <tr key={s.id} className={s.id === selectedId ? "selected" : undefined}>
                                <td>{s.id}</td>
                                <td>{s.specialty}</td>
                                <td>{s.condition_name}</td>
                                <td>
                                    {s.discharge_diagnosis ?? <span className="tag-warning">Not recorded</span>}
                                </td>
                                <td className="cell-action">
                                    <button className="btn btn-primary" onClick={() => setSelectedId(s.id)}>
                                        View
                                    </button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
            <div className="pager">
                <button className="btn" onClick={() => setSkip(skip - LIMIT)} disabled={!hasPrev || loading}>
                    ← Previous
                </button>
                <button className="btn" onClick={() => setSkip(skip + LIMIT)} disabled={!hasNext || loading}>
                    Next →
                </button>
            </div>

                        {selectedId !== null && (
                <DocumentPanel id={selectedId} onClose={() => setSelectedId(null)} />
            )}
        </div>
    );
}

export default SummaryList
