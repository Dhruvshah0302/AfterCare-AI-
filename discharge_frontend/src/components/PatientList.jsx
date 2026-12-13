function PatientList({patients}){
    if (patients.length === 0 ){
        return <p>No patients yet. Add one above </p>;
    }


return (
    <ul style={{listStyle: "none", padding: 0}}>
        {patients.map((p) => (
            <li key={p.id}
            style={{border: "1px solid #ccc", borderRadius: 8, padding: "0.75rem", marginBottom: "0.5rem"}}>
                <strong>{p.name}</strong>
                ({p.age} | {p.diagnosis})
            </li>
        ))}
    </ul>
);
}

export default PatientList;

