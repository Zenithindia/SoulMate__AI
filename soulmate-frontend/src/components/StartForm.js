import React, { useState } from "react";
import { startSession } from "../api";

function StartForm({ onStart }) {
  const [name, setName] = useState("");
  const [gender, setGender] = useState("Female");

  const handleSubmit = async () => {
    const data = await startSession(name, gender);
    onStart(data);
  };

  return (
    <div>
      <h2>Start</h2>

      <input
        placeholder="Name"
        value={name}
        onChange={(e) => setName(e.target.value)}
      />

      <select onChange={(e) => setGender(e.target.value)}>
        <option>Female</option>
        <option>Male</option>
        <option>Other</option>
      </select>

      <button onClick={handleSubmit}>Start</button>
    </div>
  );
}

export default StartForm;