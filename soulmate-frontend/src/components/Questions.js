import React, { useState } from "react";

function Questions() {
  const [answer, setAnswer] = useState("");

  const submitAnswer = async () => {
    await fetch("http://127.0.0.1:8000/answer", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ answer })
    });

    setAnswer("");
  };

  return (
    <div>
      <h3>Question</h3>

      <p>Sample Question from backend...</p>

      <input
        value={answer}
        onChange={(e) => setAnswer(e.target.value)}
      />

      <button onClick={submitAnswer}>Submit</button>
    </div>
  );
}

export default Questions;