import SummaryList from "./components/SummaryList";
import {Routes, Route} from "react-router";
import PatientPage from "./pages/PatientPage";

function NurseHome() {
    return (
        <>
            <header className="app-header">
                <div className="logo" aria-hidden="true">+</div>
                <h1 className="app-title">Discharge Summary Corpus</h1>
            </header>
            <main className="page">
                <SummaryList />
            </main>
        </>
    );
}

function NotFound() {
    return (
        <main className="page">
            <h1>Page not found</h1>
        </main>
    );
}

function App() {
    return (
        <Routes>
            <Route path="/" element={<NurseHome />} />
            <Route path="/p/:token" element={<PatientPage />} />
            <Route path="*" element={<NotFound />} />
        </Routes>
    );
}

export default App;