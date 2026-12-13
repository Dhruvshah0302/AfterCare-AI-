import { useState } from "react";

function PatientForm({ onAdd }) {
  const [name, setName] = useState("");
  const [age, setAge] = useState("");
  const [diagnosis, setDiagnosis] = useState("");
  const [error, setError] = useState(null);

  async function handleSubmit(e) {
    e.preventDefault();
    setError(null);
    try {
      await onAdd({ name, age: Number(age), diagnosis });
      setName("");
      setAge("");
      setDiagnosis("");
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <form onSubmit={handleSubmit} style={{ display: "flex", gap: "0.5rem", marginBottom: "1rem", flexWrap: "wrap" }}>
      <input placeholder="Name" value={name} onChange={(e) => setName(e.target.value)} required />
      <input placeholder="Age" type="number" value={age} onChange={(e) => setAge(e.target.value)} required />
      <input placeholder="Diagnosis" value={diagnosis} onChange={(e) => setDiagnosis(e.target.value)} required />
      <button type="submit">Add Patient</button>
      {error && <p style={{ color: "red", width: "100%" }}>Error: {error}</p>}
    </form>
  );
}

export default PatientForm;