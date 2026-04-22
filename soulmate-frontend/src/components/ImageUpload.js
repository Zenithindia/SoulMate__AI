import React, { useState } from "react";

function ImageUpload() {
  const [file, setFile] = useState(null);

  const upload = async () => {
    const formData = new FormData();
    formData.append("file", file);

    await fetch("http://127.0.0.1:8000/upload-image", {
      method: "POST",
      body: formData
    });

    alert("Uploaded!");
  };

  return (
    <div>
      <h3>Upload Image</h3>

      <input type="file" onChange={(e) => setFile(e.target.files[0])} />

      <button onClick={upload}>Upload</button>
    </div>
  );
}

export default ImageUpload;