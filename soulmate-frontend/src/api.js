// ================= BASE URL =================
const BASE_URL = "http://127.0.0.1:8000";

// ================= START SESSION =================
export const startSession = async (name, gender) => {
  try {
    const res = await fetch(`${BASE_URL}/start`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ name, gender })
    });

    return await res.json();
  } catch (error) {
    console.error("Start Session Error:", error);
  }
};

// ================= GET QUESTION =================
export const getQuestion = async () => {
  try {
    const res = await fetch(`${BASE_URL}/question`);
    return await res.json();
  } catch (error) {
    console.error("Get Question Error:", error);
  }
};

// ================= SUBMIT ANSWER =================
export const submitAnswer = async (answer) => {
  try {
    const res = await fetch(`${BASE_URL}/answer`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ answer })
    });

    return await res.json();
  } catch (error) {
    console.error("Submit Answer Error:", error);
  }
};

// ================= UPLOAD IMAGE =================
export const uploadImage = async (file) => {
  try {
    const formData = new FormData();
    formData.append("file", file);

    const res = await fetch(`${BASE_URL}/upload-image`, {
      method: "POST",
      body: formData
    });

    return await res.json();
  } catch (error) {
    console.error("Upload Image Error:", error);
  }
};

// ================= GET FINAL REPORT =================
export const getReport = async () => {
  try {
    const res = await fetch(`${BASE_URL}/report`);
    return await res.json();
  } catch (error) {
    console.error("Get Report Error:", error);
  }
};