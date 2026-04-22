import React, { useEffect, useState } from "react";

function Report() {
  const [report, setReport] = useState("");

  useEffect(() => {
    fetch("http://127.0.0.1:8000/report")
      .then(res => res.json())
      .then(data => setReport(data.summary));
  }, []);

  return (
    <div>
      <h2>Final Report</h2>
      <p>{report}</p>
    </div>
  );
}

export default Report;