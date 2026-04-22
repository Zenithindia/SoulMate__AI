

// import { useState, useEffect, useRef } from "react";

// const API = "http://localhost:8000";

// const COLORS = {
//   bg: "#fff5f5",
//   surface: "#ffffff",
//   card: "#ffffff",
//   border: "#fecaca",
//   accent: "#ef4444",
//   accentDim: "#dc2626",
//   accentLight: "#fee2e2",
//   gold: "#f87171",
//   text: "#1a0a0a",
//   muted: "#9f3333",
//   danger: "#dc2626",
//   success: "#16a34a",
// };

// const css = `
//   @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=DM+Sans:wght@300;400;500&display=swap');

//   *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

//   body {
//     background: ${COLORS.bg};
//     color: ${COLORS.text};
//     font-family: 'DM Sans', sans-serif;
//     font-size: 16px;
//     line-height: 1.6;
//     min-height: 100vh;
//   }

//   .app {
//     min-height: 100vh;
//     display: flex;
//     flex-direction: column;
//     align-items: center;
//     justify-content: flex-start;
//     padding: 2rem 1rem 4rem;
//     background:
//       radial-gradient(ellipse 80% 50% at 50% -5%, rgba(239,68,68,0.10) 0%, transparent 60%),
//       radial-gradient(ellipse 50% 30% at 90% 90%, rgba(239,68,68,0.07) 0%, transparent 50%),
//       ${COLORS.bg};
//   }

//   .header {
//     text-align: center;
//     margin-bottom: 2.5rem;
//   }

//   .header h1 {
//     font-family: 'Cormorant Garamond', serif;
//     font-size: clamp(2.2rem, 5vw, 3.2rem);
//     font-weight: 600;
//     letter-spacing: 0.02em;
//     background: linear-gradient(135deg, #dc2626 0%, #ef4444 50%, #f87171 100%);
//     -webkit-background-clip: text;
//     -webkit-text-fill-color: transparent;
//     background-clip: text;
//     line-height: 1.2;
//   }

//   .header p {
//     color: ${COLORS.muted};
//     font-size: 0.9rem;
//     margin-top: 0.5rem;
//     letter-spacing: 0.08em;
//     text-transform: uppercase;
//   }

//   .card {
//     background: ${COLORS.card};
//     border: 1.5px solid ${COLORS.border};
//     border-radius: 16px;
//     padding: 2rem;
//     width: 100%;
//     max-width: 580px;
//     box-shadow: 0 4px 24px rgba(239,68,68,0.07), 0 1px 4px rgba(239,68,68,0.05);
//   }

//   .card-label {
//     font-size: 0.75rem;
//     font-weight: 500;
//     letter-spacing: 0.12em;
//     text-transform: uppercase;
//     color: ${COLORS.muted};
//     margin-bottom: 0.5rem;
//   }

//   input[type="text"], textarea {
//     width: 100%;
//     background: #fff5f5;
//     border: 1.5px solid ${COLORS.border};
//     border-radius: 10px;
//     color: ${COLORS.text};
//     font-family: 'DM Sans', sans-serif;
//     font-size: 1rem;
//     padding: 0.75rem 1rem;
//     outline: none;
//     transition: border-color 0.2s, box-shadow 0.2s;
//   }

//   input[type="text"]:focus, textarea:focus {
//     border-color: ${COLORS.accent};
//     box-shadow: 0 0 0 3px rgba(239,68,68,0.12);
//   }

//   textarea {
//     resize: vertical;
//     min-height: 100px;
//   }

//   select {
//     width: 100%;
//     background: #fff5f5;
//     border: 1.5px solid ${COLORS.border};
//     border-radius: 10px;
//     color: ${COLORS.text};
//     font-family: 'DM Sans', sans-serif;
//     font-size: 1rem;
//     padding: 0.75rem 1rem;
//     outline: none;
//     cursor: pointer;
//     appearance: none;
//     background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'%3E%3Cpath fill='%23ef4444' d='M1 1l5 5 5-5'/%3E%3C/svg%3E");
//     background-repeat: no-repeat;
//     background-position: right 1rem center;
//     transition: border-color 0.2s, box-shadow 0.2s;
//   }

//   select:focus {
//     border-color: ${COLORS.accent};
//     box-shadow: 0 0 0 3px rgba(239,68,68,0.12);
//   }

//   .btn {
//     display: inline-flex;
//     align-items: center;
//     justify-content: center;
//     gap: 0.5rem;
//     padding: 0.7rem 1.5rem;
//     border-radius: 10px;
//     font-family: 'DM Sans', sans-serif;
//     font-size: 0.95rem;
//     font-weight: 500;
//     cursor: pointer;
//     transition: all 0.18s;
//     border: none;
//   }

//   .btn-primary {
//     background: linear-gradient(135deg, ${COLORS.accentDim}, ${COLORS.accent});
//     color: white;
//     box-shadow: 0 2px 12px rgba(239,68,68,0.25);
//   }

//   .btn-primary:hover:not(:disabled) {
//     opacity: 0.90;
//     transform: translateY(-1px);
//     box-shadow: 0 4px 18px rgba(239,68,68,0.32);
//   }

//   .btn-ghost {
//     background: transparent;
//     border: 1.5px solid ${COLORS.border};
//     color: ${COLORS.muted};
//   }

//   .btn-ghost:hover {
//     border-color: ${COLORS.accent};
//     color: ${COLORS.accent};
//     background: ${COLORS.accentLight};
//   }

//   .btn:disabled {
//     opacity: 0.4;
//     cursor: not-allowed;
//   }

//   .btn-full { width: 100%; }

//   .progress-bar-wrap {
//     background: ${COLORS.accentLight};
//     border-radius: 99px;
//     height: 5px;
//     overflow: hidden;
//     margin-bottom: 0.4rem;
//   }

//   .progress-bar-fill {
//     height: 100%;
//     border-radius: 99px;
//     background: linear-gradient(90deg, ${COLORS.accentDim}, ${COLORS.accent});
//     transition: width 0.4s ease;
//   }

//   .level-badge {
//     display: inline-flex;
//     align-items: center;
//     gap: 0.4rem;
//     background: ${COLORS.accentLight};
//     border: 1.5px solid #fca5a5;
//     color: ${COLORS.accentDim};
//     border-radius: 99px;
//     font-size: 0.75rem;
//     font-weight: 500;
//     letter-spacing: 0.06em;
//     padding: 0.25rem 0.75rem;
//   }

//   .question-text {
//     font-family: 'Cormorant Garamond', serif;
//     font-size: 1.45rem;
//     font-weight: 500;
//     line-height: 1.45;
//     color: ${COLORS.text};
//     margin: 1.2rem 0 1.5rem;
//   }

//   .orb {
//     width: 8px;
//     height: 8px;
//     border-radius: 50%;
//     background: ${COLORS.accent};
//     display: inline-block;
//     animation: pulse 2s ease-in-out infinite;
//   }

//   @keyframes pulse {
//     0%, 100% { opacity: 1; }
//     50% { opacity: 0.35; }
//   }

//   .fade-in {
//     animation: fadeIn 0.4s ease forwards;
//   }

//   @keyframes fadeIn {
//     from { opacity: 0; transform: translateY(8px); }
//     to { opacity: 1; transform: translateY(0); }
//   }

//   .divider {
//     border: none;
//     border-top: 1.5px solid ${COLORS.border};
//     margin: 1.5rem 0;
//   }

//   .image-zone {
//     border: 1.5px dashed #fca5a5;
//     border-radius: 12px;
//     padding: 1.5rem;
//     text-align: center;
//     cursor: pointer;
//     transition: border-color 0.2s, background 0.2s;
//     position: relative;
//     background: #fff5f5;
//   }

//   .image-zone:hover {
//     border-color: ${COLORS.accent};
//     background: ${COLORS.accentLight};
//   }

//   .image-zone input {
//     position: absolute; inset: 0;
//     opacity: 0;
//     cursor: pointer;
//     width: 100%; height: 100%;
//   }

//   .image-preview {
//     width: 100%;
//     max-height: 200px;
//     object-fit: cover;
//     border-radius: 10px;
//     margin-top: 1rem;
//   }

//   .report-section {
//     background: #fff5f5;
//     border: 1.5px solid ${COLORS.border};
//     border-radius: 12px;
//     padding: 1.25rem;
//     margin-bottom: 1rem;
//   }

//   .report-section h3 {
//     font-family: 'Cormorant Garamond', serif;
//     font-size: 1.1rem;
//     font-weight: 600;
//     color: ${COLORS.accentDim};
//     margin-bottom: 0.5rem;
//   }

//   .score-ring {
//     display: flex;
//     flex-direction: column;
//     align-items: center;
//     justify-content: center;
//     width: 90px;
//     height: 90px;
//     border-radius: 50%;
//     border: 3px solid ${COLORS.accent};
//     background: ${COLORS.accentLight};
//     font-family: 'Cormorant Garamond', serif;
//     font-size: 2rem;
//     font-weight: 600;
//     color: ${COLORS.accentDim};
//     flex-shrink: 0;
//   }

//   .alert {
//     padding: 0.75rem 1rem;
//     border-radius: 10px;
//     font-size: 0.9rem;
//     margin-bottom: 1rem;
//   }

//   .alert-error {
//     background: #fee2e2;
//     border: 1.5px solid #fca5a5;
//     color: ${COLORS.danger};
//   }

//   .alert-success {
//     background: #dcfce7;
//     border: 1.5px solid #86efac;
//     color: ${COLORS.success};
//   }

//   .spinner {
//     width: 20px; height: 20px;
//     border: 2px solid rgba(239,68,68,0.2);
//     border-top-color: ${COLORS.accent};
//     border-radius: 50%;
//     animation: spin 0.7s linear infinite;
//     display: inline-block;
//   }

//   @keyframes spin { to { transform: rotate(360deg); } }

//   .chat-history {
//     display: flex;
//     flex-direction: column;
//     gap: 0.75rem;
//     max-height: 260px;
//     overflow-y: auto;
//     padding-right: 4px;
//   }

//   .chat-history::-webkit-scrollbar { width: 4px; }
//   .chat-history::-webkit-scrollbar-track { background: transparent; }
//   .chat-history::-webkit-scrollbar-thumb { background: #fca5a5; border-radius: 99px; }

//   .chat-item {
//     background: #fff5f5;
//     border-radius: 10px;
//     padding: 0.75rem 1rem;
//     border-left: 3px solid ${COLORS.accent};
//   }

//   .chat-q {
//     font-size: 0.8rem;
//     color: ${COLORS.muted};
//     margin-bottom: 0.25rem;
//   }

//   .chat-a {
//     font-size: 0.9rem;
//     color: ${COLORS.text};
//   }
// `;

// // ─── SCREEN: Start ───────────────────────────────────────────────────
// function StartScreen({ onStart }) {
//   const [name, setName] = useState("");
//   const [gender, setGender] = useState("Female");
//   const [loading, setLoading] = useState(false);
//   const [error, setError] = useState("");

//   async function handleSubmit() {
//     if (!name.trim()) return;
//     setLoading(true);
//     setError("");
//     try {
//       const r = await fetch(`${API}/start`, {
//         method: "POST",
//         headers: { "Content-Type": "application/json" },
//         body: JSON.stringify({ name: name.trim(), gender }),
//       });
//       const d = await r.json();
//       if (d.message) onStart({ name: name.trim(), gender });
//       else setError(d.error || "Failed to start");
//     } catch {
//       setError("Cannot connect to API. Is the server running?");
//     }
//     setLoading(false);
//   }

//   return (
//     <div className="card fade-in">
//       <div style={{ textAlign: "center", marginBottom: "1.5rem" }}>
//         <div style={{ fontSize: "2.5rem", marginBottom: "0.5rem", color: COLORS.accent }}>♥</div>
//         <p style={{ color: COLORS.muted, fontSize: "0.9rem" }}>
//           Begin your compatibility journey
//         </p>
//       </div>

//       {error && <div className="alert alert-error">{error}</div>}

//       <div style={{ marginBottom: "1.2rem" }}>
//         <div className="card-label">Your name</div>
//         <input
//           type="text"
//           placeholder="Enter your name"
//           value={name}
//           onChange={(e) => setName(e.target.value)}
//           onKeyDown={(e) => e.key === "Enter" && handleSubmit()}
//         />
//       </div>

//       <div style={{ marginBottom: "1.5rem" }}>
//         <div className="card-label">Gender</div>
//         <select value={gender} onChange={(e) => setGender(e.target.value)}>
//           <option>Female</option>
//           <option>Male</option>
//           <option>Other</option>
//         </select>
//       </div>

//       <button
//         className="btn btn-primary btn-full"
//         onClick={handleSubmit}
//         disabled={!name.trim() || loading}
//       >
//         {loading ? <span className="spinner" /> : "Begin Session →"}
//       </button>
//     </div>
//   );
// }

// // ─── SCREEN: Question ────────────────────────────────────────────────
// function QuestionScreen({ user, onFinish }) {
//   const [qData, setQData] = useState(null);
//   const [answer, setAnswer] = useState("");
//   const [loading, setLoading] = useState(true);
//   const [submitting, setSubmitting] = useState(false);
//   const [error, setError] = useState("");
//   const [chat, setChat] = useState([]);
//   const [imageFile, setImageFile] = useState(null);
//   const [imagePreview, setImagePreview] = useState(null);
//   const [imageUploaded, setImageUploaded] = useState(false);
//   const [uploadingImage, setUploadingImage] = useState(false);
//   const [imageAnalysis, setImageAnalysis] = useState(null);
//   const textRef = useRef(null);

//   useEffect(() => { fetchQuestion(); }, []);

//   async function fetchQuestion() {
//     setLoading(true);
//     setError("");
//     try {
//       const r = await fetch(`${API}/question`);
//       const d = await r.json();
//       if (d.finished) { onFinish(); return; }
//       setQData(d);
//       setAnswer("");
//       setTimeout(() => textRef.current?.focus(), 100);
//     } catch {
//       setError("Network error fetching question.");
//     }
//     setLoading(false);
//   }

//   async function submitAnswer() {
//     if (!answer.trim()) return;
//     setSubmitting(true);
//     setError("");
//     try {
//       const r = await fetch(`${API}/answer`, {
//         method: "POST",
//         headers: { "Content-Type": "application/json" },
//         body: JSON.stringify({ answer: answer.trim() }),
//       });
//       const d = await r.json();
//       if (d.error) { setError(d.error); setSubmitting(false); return; }

//       setChat((prev) => [
//         ...prev,
//         { question: qData.question, answer: answer.trim() },
//       ]);

//       if (d.finished) { onFinish(); return; }
//       fetchQuestion();
//     } catch {
//       setError("Network error submitting answer.");
//     }
//     setSubmitting(false);
//   }

//   function handleImageChange(e) {
//     const file = e.target.files?.[0];
//     if (!file) return;
//     setImageFile(file);
//     setImagePreview(URL.createObjectURL(file));
//     setImageAnalysis(null);
//     setImageUploaded(false);
//   }

//   async function uploadImage() {
//     if (!imageFile) return;
//     setUploadingImage(true);
//     setError("");
//     const form = new FormData();
//     form.append("file", imageFile);
//     try {
//       const r = await fetch(`${API}/upload-image`, { method: "POST", body: form });
//       if (!r.ok) {
//         const errorText = await r.text();
//         setError(`Upload failed: ${r.status} ${r.statusText}`);
//         return;
//       }
//       const d = await r.json();
//       if (d.error) {
//         setError(`Error: ${d.error}`);
//       } else if (d.status === "success") {
//         setImageUploaded(true);
//         setImageAnalysis(d.result);
//       } else {
//         setError("Unexpected response from server");
//       }
//     } catch (err) {
//       setError(`Image upload failed: ${err.message}`);
//     }
//     setUploadingImage(false);
//   }

//   const levelPct = qData
//     ? (qData.level_progress.current / qData.level_progress.total) * 100
//     : 0;

//   return (
//     <div style={{ width: "100%", maxWidth: 580 }}>
//       {/* Image upload */}
//       <div className="card fade-in" style={{ marginBottom: "1rem" }}>
//         <div className="card-label" style={{ marginBottom: "0.75rem" }}>
//           Photo (optional)
//         </div>
//         <div className="image-zone">
//           <input type="file" accept="image/*" onChange={handleImageChange} />
//           {imagePreview ? (
//             <img src={imagePreview} className="image-preview" alt="Preview" />
//           ) : (
//             <div style={{ color: COLORS.muted, fontSize: "0.9rem" }}>
//               <div style={{ fontSize: "1.5rem", marginBottom: "0.25rem", color: COLORS.accent }}>⊕</div>
//               Tap to upload your photo
//             </div>
//           )}
//         </div>
//         {imageFile && !imageUploaded && (
//           <button
//             className="btn btn-ghost btn-full"
//             style={{ marginTop: "0.75rem" }}
//             onClick={uploadImage}
//             disabled={uploadingImage}
//           >
//             {uploadingImage ? <span className="spinner" /> : "Analyze photo"}
//           </button>
//         )}
//         {imageUploaded && (
//           <>
//             <div className="alert alert-success" style={{ marginTop: "0.75rem", marginBottom: "0.75rem" }}>
//               Photo analyzed successfully ✨
//             </div>

//             {imageAnalysis && (
//               <div style={{ marginTop: "1rem", background: "#fff5f5", border: `1.5px solid ${COLORS.border}`, borderRadius: "10px", padding: "1rem" }}>
//                 <div style={{ fontSize: "0.75rem", fontWeight: "500", letterSpacing: "0.12em", textTransform: "uppercase", color: COLORS.accentDim, marginBottom: "1rem" }}>
//                   ♥ Appearance Analysis
//                 </div>

//                 <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "0.75rem", marginBottom: "0.75rem" }}>
//                   {[
//                     { label: "Face Shape", value: imageAnalysis.face },
//                     { label: "Body Type", value: imageAnalysis.body },
//                     { label: "Skin Tone", value: imageAnalysis.skin },
//                     { label: "Score", value: `${imageAnalysis.score}/10`, accent: true },
//                   ].map(({ label, value, accent }) => (
//                     <div key={label} style={{ background: "#ffffff", border: `1.5px solid ${COLORS.border}`, borderRadius: "8px", padding: "0.75rem" }}>
//                       <div style={{ fontSize: "0.7rem", color: COLORS.muted, marginBottom: "0.4rem", textTransform: "uppercase", letterSpacing: "0.08em" }}>{label}</div>
//                       <div style={{ fontSize: "0.95rem", color: accent ? COLORS.accentDim : COLORS.text, fontWeight: "500", textTransform: "capitalize" }}>{value}</div>
//                     </div>
//                   ))}
//                 </div>

//                 <div style={{ fontSize: "0.8rem", color: COLORS.muted, textAlign: "center", marginTop: "0.75rem" }}>
//                   Compatibility Index: {imageAnalysis.score_percent}%
//                 </div>
//               </div>
//             )}
//           </>
//         )}
//       </div>

//       {/* Question card */}
//       <div className="card fade-in">
//         {error && <div className="alert alert-error">{error}</div>}

//         {loading ? (
//           <div style={{ textAlign: "center", padding: "2rem" }}>
//             <span className="spinner" style={{ width: 28, height: 28, borderWidth: 3 }} />
//           </div>
//         ) : qData ? (
//           <>
//             <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: "1rem" }}>
//               <span className="level-badge">
//                 <span className="orb" />
//                 {qData.title}
//               </span>
//               <span style={{ fontSize: "0.78rem", color: COLORS.muted }}>
//                 {qData.level_progress.current} / {qData.level_progress.total}
//               </span>
//             </div>

//             <div className="progress-bar-wrap">
//               <div className="progress-bar-fill" style={{ width: `${levelPct}%` }} />
//             </div>

//             <p className="question-text">{qData.question}</p>

//             <textarea
//               ref={textRef}
//               placeholder="Share your thoughts..."
//               value={answer}
//               onChange={(e) => setAnswer(e.target.value)}
//               onKeyDown={(e) => {
//                 if (e.key === "Enter" && e.ctrlKey) submitAnswer();
//               }}
//             />
//             <p style={{ fontSize: "0.75rem", color: COLORS.muted, marginTop: "0.4rem", marginBottom: "1rem" }}>
//               Ctrl + Enter to submit
//             </p>

//             <button
//               className="btn btn-primary btn-full"
//               onClick={submitAnswer}
//               disabled={!answer.trim() || submitting}
//             >
//               {submitting ? <span className="spinner" /> : "Submit →"}
//             </button>
//           </>
//         ) : null}
//       </div>

//       {/* Chat history */}
//       {chat.length > 0 && (
//         <div className="card fade-in" style={{ marginTop: "1rem" }}>
//           <div className="card-label" style={{ marginBottom: "0.75rem" }}>
//             Your answers so far
//           </div>
//           <div className="chat-history">
//             {chat.map((item, i) => (
//               <div className="chat-item" key={i}>
//                 <div className="chat-q">{item.question}</div>
//                 <div className="chat-a">{item.answer}</div>
//               </div>
//             ))}
//           </div>
//         </div>
//       )}
//     </div>
//   );
// }

// // ─── SCREEN: Report ──────────────────────────────────────────────────
// function ReportScreen({ user, onRestart }) {
//   const [report, setReport] = useState(null);
//   const [loading, setLoading] = useState(true);
//   const [error, setError] = useState("");

//   useEffect(() => { fetchReport(); }, []);

//   async function fetchReport() {
//     setLoading(true);
//     setError("");
//     try {
//       const r = await fetch(`${API}/report`);
//       const d = await r.json();
//       if (d.error) { setError(d.error); setLoading(false); return; }
//       setReport(d);
//     } catch {
//       setError("Failed to generate report.");
//     }
//     setLoading(false);
//   }

//   function extractScore(text) {
//     const m = text?.match(/readiness score[^\d]*(\d+)/i);
//     return m ? parseInt(m[1]) : null;
//   }

//   function parseSections(text) {
//     if (!text) return [];
//     const lines = text.split("\n").filter((l) => l.trim());
//     const sections = [];
//     let current = null;
//     for (const line of lines) {
//       if (/^\d+\.\s/.test(line) || /^#+\s/.test(line)) {
//         if (current) sections.push(current);
//         current = { title: line.replace(/^[\d.#\s]+/, "").trim(), body: "" };
//       } else if (current) {
//         current.body += (current.body ? " " : "") + line.trim();
//       } else {
//         sections.push({ title: "", body: line });
//       }
//     }
//     if (current) sections.push(current);
//     return sections;
//   }

//   if (loading) {
//     return (
//       <div className="card fade-in" style={{ maxWidth: 580, textAlign: "center", padding: "3rem" }}>
//         <span className="spinner" style={{ width: 36, height: 36, borderWidth: 3, display: "block", margin: "0 auto 1rem" }} />
//         <p style={{ color: COLORS.muted, fontFamily: "'Cormorant Garamond', serif", fontSize: "1.1rem" }}>
//           Generating your psychological profile…
//         </p>
//       </div>
//     );
//   }

//   if (error) {
//     return (
//       <div className="card fade-in" style={{ maxWidth: 580 }}>
//         <div className="alert alert-error">{error}</div>
//         <button className="btn btn-ghost" onClick={fetchReport}>Retry</button>
//       </div>
//     );
//   }

//   const score = extractScore(report?.summary);
//   const sections = parseSections(report?.summary);

//   return (
//     <div style={{ width: "100%", maxWidth: 580 }} className="fade-in">
//       <div className="card" style={{ marginBottom: "1rem", textAlign: "center" }}>
//         <div style={{ fontFamily: "'Cormorant Garamond', serif", fontSize: "0.85rem", letterSpacing: "0.12em", textTransform: "uppercase", color: COLORS.muted, marginBottom: "0.5rem" }}>
//           Compatibility Report
//         </div>
//         <div style={{ fontFamily: "'Cormorant Garamond', serif", fontSize: "1.7rem", fontWeight: 600, color: COLORS.text }}>
//           {report?.name || user?.name}
//         </div>
//         {score !== null && (
//           <div style={{ display: "flex", justifyContent: "center", marginTop: "1.2rem" }}>
//             <div className="score-ring">{score}</div>
//           </div>
//         )}
//         {score !== null && (
//           <p style={{ fontSize: "0.8rem", color: COLORS.muted, marginTop: "0.5rem" }}>
//             Relationship Readiness Score / 10
//           </p>
//         )}
//       </div>

//       {sections.length > 0 ? (
//         sections.map((s, i) =>
//           s.body ? (
//             <div className="report-section" key={i}>
//               {s.title && <h3>{s.title}</h3>}
//               <p style={{ fontSize: "0.92rem", color: "#5a2020", lineHeight: 1.65 }}>{s.body}</p>
//             </div>
//           ) : null
//         )
//       ) : (
//         <div className="report-section">
//           <p style={{ fontSize: "0.92rem", color: "#5a2020", lineHeight: 1.65 }}>
//             {report?.summary}
//           </p>
//         </div>
//       )}

//       <button
//         className="btn btn-ghost btn-full"
//         style={{ marginTop: "1rem" }}
//         onClick={onRestart}
//       >
//         Start over
//       </button>
//     </div>
//   );
// }

// // ─── APP ROOT ────────────────────────────────────────────────────────
// export default function App() {
//   const [screen, setScreen] = useState("start");
//   const [user, setUser] = useState(null);

//   function handleStart(u) {
//     setUser(u);
//     setScreen("questions");
//   }

//   function handleRestart() {
//     setUser(null);
//     setScreen("start");
//   }

//   return (
//     <>
//       <style>{css}</style>
//       <div className="app">
//         <div className="header">
//           <h1>SoulMate AI</h1>
//           <p>Adaptive Compatibility Engine</p>
//         </div>

//         {screen === "start" && <StartScreen onStart={handleStart} />}
//         {screen === "questions" && (
//           <QuestionScreen user={user} onFinish={() => setScreen("report")} />
//         )}
//         {screen === "report" && (
//           <ReportScreen user={user} onRestart={handleRestart} />
//         )}
//       </div>
//     </>
//   );
// }


import { useState, useEffect, useRef } from "react";

const API = "http://localhost:8000";

const css = `
  @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,600;0,700;1,400;1,600&family=Lato:wght@300;400;700&display=swap');

  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  :root {
    --rose:        #c0394b;
    --rose-dark:   #8b1a28;
    --rose-light:  #f7d6db;
    --blush:       #fdf0f2;
    --petal:       #f9e4e8;
    --gold:        #c9956a;
    --gold-light:  #f5e6da;
    --text:        #2d1219;
    --muted:       #9a5060;
    --white:       #ffffff;
    --border:      rgba(192,57,75,0.22);
    --shadow:      rgba(139,26,40,0.14);
  }

  // body {
  //   background: var(--blush);
  //   color: var(--text);
  //   font-family: 'Lato', sans-serif;
  //   font-size: 16px;
  //   line-height: 1.6;
  //   min-height: 100vh;
  //   overflow-x: hidden;
  // }

body {
  background: 
    linear-gradient(rgba(253, 240, 242, 0.88), rgba(253, 240, 242, 0.92)),
    url("https://images.unsplash.com/photo-1516589178581-6cd7833ae3b2?q=80&w=2070&auto=format&fit=crop");
    
  background-size: cover;
  background-position: center;
  background-attachment: fixed;

  color: var(--text);
  font-family: 'Lato', sans-serif;
  font-size: 16px;
  line-height: 1.6;
  min-height: 100vh;
  overflow-x: hidden;
}

  /* ── Floating petals background ── */
  .petal-canvas {
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    overflow: hidden;
  }

  .petal {
    position: absolute;
    top: -60px;
    width: 18px;
    height: 22px;
    background: radial-gradient(ellipse at 40% 35%, #f9c6cf 0%, #e07080 60%, #c0394b 100%);
    border-radius: 80% 20% 80% 20% / 70% 30% 70% 30%;
    opacity: 0;
    animation: fall linear infinite;
    filter: blur(0.4px);
  }

  @keyframes fall {
    0%   { opacity: 0;   transform: translateY(0) rotate(0deg) scale(1); }
    5%   { opacity: 0.7; }
    90%  { opacity: 0.5; }
    100% { opacity: 0;   transform: translateY(110vh) rotate(360deg) scale(0.7); }
  }

  /* ── Hearbeat shimmer behind card ── */
  .heartbeat-glow {
    position: absolute;
    inset: -60px;
    background: radial-gradient(ellipse 70% 60% at 50% 50%,
      rgba(192,57,75,0.18) 0%,
      rgba(192,57,75,0.06) 50%,
      transparent 75%);
    border-radius: 50%;
    animation: heartbeat 2.8s ease-in-out infinite;
    pointer-events: none;
    z-index: -1;
  }
  @keyframes heartbeat {
    0%,100% { transform: scale(1);   opacity: 1; }
    14%     { transform: scale(1.08); opacity: 0.85; }
    28%     { transform: scale(0.97); opacity: 1; }
    42%     { transform: scale(1.05); opacity: 0.85; }
  }

  /* ── App shell ── */
  .app {
    position: relative;
    z-index: 1;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-start;
    padding: 2.5rem 1rem 5rem;
  }

  /* ── Header ── */
  .header {
    text-align: center;
    margin-bottom: 2.8rem;
    position: relative;
  }

  .header-ornament {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.7rem;
    margin-bottom: 0.6rem;
    opacity: 0.75;
  }
  .header-ornament span {
    display: block;
    width: 48px;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--rose));
  }
  .header-ornament span:last-child {
    background: linear-gradient(90deg, var(--rose), transparent);
  }
  .header-ornament svg {
    flex-shrink: 0;
  }

  // .header h1 {
  //   font-family: 'Playfair Display', serif;
  //   font-size: clamp(2.6rem, 6vw, 4rem);
  //   font-weight: 700;
  //   font-style: italic;
  //   letter-spacing: -0.01em;
  //   background: linear-gradient(140deg, var(--rose-dark) 0%, var(--rose) 45%, var(--gold) 100%);
  //   -webkit-background-clip: text;
  //   -webkit-text-fill-color: transparent;
  //   background-clip: text;
  //   line-height: 1.15;
  //   animation: titleReveal 0.9s cubic-bezier(0.22,1,0.36,1) both;
  // }

.header h1 {
  font-family: 'Playfair Display', serif;
  font-size: clamp(2.6rem, 6vw, 4rem);
  font-weight: 700;
  font-style: italic;

  background: linear-gradient(140deg, #8b1a28, #c0394b, #f4a6b1);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;

  text-shadow: 0 4px 20px rgba(192,57,75,0.25);
}

  @keyframes titleReveal {
    from { opacity: 0; transform: translateY(18px) scale(0.96); }
    to   { opacity: 1; transform: none; }
  }

  .header-sub {
    color: var(--muted);
    font-size: 0.78rem;
    margin-top: 0.55rem;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    font-weight: 700;
    animation: titleReveal 0.9s 0.15s cubic-bezier(0.22,1,0.36,1) both;
  }

  /* ── Card ── */
  // .card {
  //   position: relative;
  //   background: var(--white);
  //   border: 1.5px solid var(--border);
  //   border-radius: 22px;
  //   padding: 2.4rem 2.2rem;
  //   width: 100%;
  //   max-width: 520px;
  //   box-shadow:
  //     0 2px 0 rgba(255,255,255,0.8) inset,
  //     0 8px 40px var(--shadow),
  //     0 2px 8px rgba(192,57,75,0.08);
  //   animation: cardReveal 0.8s 0.2s cubic-bezier(0.22,1,0.36,1) both;
  // }

  .card {
  position: relative;
  background: rgba(255, 255, 255, 0.75);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);

  border: 1.5px solid rgba(255,255,255,0.35);
  border-radius: 22px;
  padding: 2.4rem 2.2rem;
  width: 100%;
  max-width: 520px;

  box-shadow:
    0 10px 40px rgba(0,0,0,0.12),
    0 2px 8px rgba(192,57,75,0.1);
}

  @keyframes cardReveal {
    from { opacity: 0; transform: translateY(24px); }
    to   { opacity: 1; transform: none; }
  }

  /* Decorative top ribbon */
  .card::before {
    content: '';
    display: block;
    position: absolute;
    top: 0; left: 10%; right: 10%;
    height: 3px;
    border-radius: 0 0 4px 4px;
    background: linear-gradient(90deg, transparent, var(--rose-dark) 20%, var(--rose) 50%, var(--gold) 80%, transparent);
  }

  /* ── Card heart icon ── */
  .card-heart {
    display: flex;
    flex-direction: column;
    align-items: center;
    margin-bottom: 1.6rem;
    gap: 0.6rem;
  }

  .card-heart svg {
    filter: drop-shadow(0 4px 14px rgba(192,57,75,0.4));
    animation: heartbeat 2.8s ease-in-out infinite;
  }

  .card-heart-text {
    font-family: 'Playfair Display', serif;
    font-style: italic;
    color: var(--muted);
    font-size: 1rem;
    letter-spacing: 0.03em;
  }

  /* ── Label ── */
  .card-label {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.5rem;
  }

  /* ── Inputs ── */
  input[type="text"], textarea {
    width: 100%;
    background: var(--petal);
    border: 1.5px solid var(--border);
    border-radius: 12px;
    color: var(--text);
    font-family: 'Lato', sans-serif;
    font-size: 1rem;
    padding: 0.85rem 1.1rem;
    outline: none;
    transition: border-color 0.2s, box-shadow 0.2s, background 0.2s;
  }

  input[type="text"]:focus, textarea:focus {
    border-color: var(--rose);
    background: var(--white);
    box-shadow: 0 0 0 4px rgba(192,57,75,0.10);
  }

  textarea { resize: vertical; min-height: 100px; }

  /* ── Select ── */
  select {
    width: 100%;
    background: var(--petal);
    border: 1.5px solid var(--border);
    border-radius: 12px;
    color: var(--text);
    font-family: 'Lato', sans-serif;
    font-size: 1rem;
    padding: 0.85rem 2.5rem 0.85rem 1.1rem;
    outline: none;
    cursor: pointer;
    appearance: none;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='11' height='7' viewBox='0 0 11 7'%3E%3Cpath fill='%23c0394b' d='M1 1l4.5 4.5L10 1'/%3E%3C/svg%3E");
    background-repeat: no-repeat;
    background-position: right 1rem center;
    transition: border-color 0.2s, box-shadow 0.2s;
  }

  select:focus {
    border-color: var(--rose);
    box-shadow: 0 0 0 4px rgba(192,57,75,0.10);
  }

  /* ── Divider ── */
  .divider {
    display: flex;
    align-items: center;
    gap: 0.8rem;
    margin: 1.6rem 0;
  }
  .divider::before, .divider::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--border);
  }
  .divider-icon { color: var(--rose); font-size: 0.9rem; opacity: 0.6; }

  /* ── Buttons ── */
  .btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
    padding: 0.85rem 1.8rem;
    border-radius: 12px;
    font-family: 'Lato', sans-serif;
    font-size: 0.95rem;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.18s;
    border: none;
    letter-spacing: 0.05em;
  }

  .btn-primary {
    background: linear-gradient(140deg, var(--rose-dark) 0%, var(--rose) 60%, #e05068 100%);
    color: white;
    box-shadow: 0 4px 20px rgba(192,57,75,0.35), 0 1px 0 rgba(255,255,255,0.15) inset;
  }

  .btn-primary:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 8px 28px rgba(192,57,75,0.42);
  }

  .btn-primary:active:not(:disabled) {
    transform: translateY(0);
  }

  .btn-ghost {
    background: transparent;
    border: 1.5px solid var(--border);
    color: var(--muted);
  }
  .btn-ghost:hover {
    border-color: var(--rose);
    color: var(--rose);
    background: var(--petal);
  }

  .btn:disabled { opacity: 0.38; cursor: not-allowed; }
  .btn-full { width: 100%; }

  /* ── Progress ── */
  .progress-bar-wrap {
    background: var(--rose-light);
    border-radius: 99px;
    height: 4px;
    overflow: hidden;
    margin-bottom: 0.5rem;
  }
  .progress-bar-fill {
    height: 100%;
    border-radius: 99px;
    background: linear-gradient(90deg, var(--rose-dark), var(--rose), var(--gold));
    transition: width 0.5s cubic-bezier(0.34,1.56,0.64,1);
  }

  /* ── Level badge ── */
  .level-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    background: linear-gradient(135deg, var(--rose-light), var(--gold-light));
    border: 1.5px solid rgba(192,57,75,0.2);
    color: var(--rose-dark);
    border-radius: 99px;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 0.3rem 0.9rem;
  }

  /* ── Question text ── */
  .question-text {
    font-family: 'Playfair Display', serif;
    font-size: 1.35rem;
    font-weight: 400;
    font-style: italic;
    line-height: 1.5;
    color: var(--text);
    margin: 1.2rem 0 1.4rem;
  }

  /* ── Orb ── */
  .orb {
    width: 7px; height: 7px;
    border-radius: 50%;
    background: var(--rose);
    display: inline-block;
    animation: pulse 2.2s ease-in-out infinite;
  }
  @keyframes pulse {
    0%,100% { opacity: 1; transform: scale(1); }
    50%      { opacity: 0.3; transform: scale(0.75); }
  }

  /* ── Alerts ── */
  .alert {
    padding: 0.75rem 1rem;
    border-radius: 10px;
    font-size: 0.88rem;
    margin-bottom: 1rem;
  }
  .alert-error   { background: #fee2e2; border: 1.5px solid #fca5a5; color: #b91c1c; }
  .alert-success { background: #dcfce7; border: 1.5px solid #86efac; color: #15803d; }

  /* ── Spinner ── */
  .spinner {
    width: 20px; height: 20px;
    border: 2.5px solid rgba(192,57,75,0.2);
    border-top-color: var(--rose);
    border-radius: 50%;
    animation: spin 0.65s linear infinite;
    display: inline-block;
  }
  @keyframes spin { to { transform: rotate(360deg); } }

  /* ── Image zone ── */
  .image-zone {
    border: 1.5px dashed rgba(192,57,75,0.35);
    border-radius: 14px;
    padding: 1.5rem;
    text-align: center;
    cursor: pointer;
    transition: border-color 0.2s, background 0.2s;
    position: relative;
    background: var(--petal);
  }
  .image-zone:hover { border-color: var(--rose); background: var(--rose-light); }
  .image-zone input {
    position: absolute; inset: 0;
    opacity: 0; cursor: pointer;
    width: 100%; height: 100%;
  }
  .image-preview {
    width: 100%; max-height: 200px;
    object-fit: cover; border-radius: 10px; margin-top: 1rem;
  }

  /* ── Report ── */
  .report-section {
    background: var(--petal);
    border: 1.5px solid var(--border);
    border-radius: 14px;
    padding: 1.3rem 1.4rem;
    margin-bottom: 1rem;
  }
  .report-section h3 {
    font-family: 'Playfair Display', serif;
    font-size: 1.05rem;
    font-weight: 600;
    color: var(--rose-dark);
    margin-bottom: 0.45rem;
  }

  .score-ring {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    width: 96px; height: 96px;
    border-radius: 50%;
    border: 3px solid var(--rose);
    background: radial-gradient(circle, var(--rose-light) 0%, var(--petal) 100%);
    box-shadow: 0 0 0 6px rgba(192,57,75,0.10), 0 4px 18px var(--shadow);
    font-family: 'Playfair Display', serif;
    font-size: 2.2rem;
    font-weight: 700;
    color: var(--rose-dark);
    flex-shrink: 0;
  }

  /* ── Chat history ── */
  .chat-history {
    display: flex; flex-direction: column; gap: 0.7rem;
    max-height: 260px; overflow-y: auto; padding-right: 4px;
  }
  .chat-history::-webkit-scrollbar { width: 4px; }
  .chat-history::-webkit-scrollbar-track { background: transparent; }
  .chat-history::-webkit-scrollbar-thumb { background: #fca5a5; border-radius: 99px; }

  .chat-item {
    background: var(--petal);
    border-radius: 10px;
    padding: 0.8rem 1rem;
    border-left: 3px solid var(--rose);
  }
  .chat-q { font-size: 0.78rem; color: var(--muted); margin-bottom: 0.2rem; }
  .chat-a { font-size: 0.9rem; color: var(--text); }

  /* ── Fade in ── */
  .fade-in {
    animation: fadeIn 0.5s cubic-bezier(0.22,1,0.36,1) both;
  }
  @keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to   { opacity: 1; transform: none; }
  }

  /* ── Footer quote ── */
  .footer-quote {
    margin-top: 2.5rem;
    text-align: center;
    font-family: 'Playfair Display', serif;
    font-style: italic;
    font-size: 0.88rem;
    color: var(--muted);
    opacity: 0.7;
    max-width: 320px;
    line-height: 1.6;
  }
`;

// ─── Floating Petals ────────────────────────────────────────────────
function PetalCanvas() {
  const petals = Array.from({ length: 18 }, (_, i) => ({
    id: i,
    left: `${Math.random() * 100}%`,
    delay: `${Math.random() * 14}s`,
    duration: `${8 + Math.random() * 10}s`,
    size: `${14 + Math.random() * 12}px`,
    rotate: `${Math.random() * 60 - 30}deg`,
  }));

  return (
    <div className="petal-canvas">
      {petals.map((p) => (
        <div
          key={p.id}
          className="petal"
          style={{
            left: p.left,
            width: p.size,
            height: `calc(${p.size} * 1.25)`,
            animationDelay: p.delay,
            animationDuration: p.duration,
            transform: `rotate(${p.rotate})`,
          }}
        />
      ))}
    </div>
  );
}

// ─── Heart SVG ──────────────────────────────────────────────────────
function HeartIcon({ size = 52, glow = true }) {
  return (
    <svg width={size} height={size} viewBox="0 0 52 48" fill="none">
      <defs>
        <linearGradient id="hg" x1="0" y1="0" x2="52" y2="48" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#8b1a28" />
          <stop offset="50%" stopColor="#c0394b" />
          <stop offset="100%" stopColor="#e07080" />
        </linearGradient>
        {glow && (
          <filter id="glow">
            <feGaussianBlur stdDeviation="2.5" result="blur" />
            <feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge>
          </filter>
        )}
      </defs>
      <path
        d="M26 44s-20-13.5-20-24a10 10 0 0 1 20-2.5A10 10 0 0 1 46 20c0 10.5-20 24-20 24z"
        fill="url(#hg)"
        filter={glow ? "url(#glow)" : undefined}
      />
      <path
        d="M18 16c-2 1.5-3 4-3 6"
        stroke="rgba(255,255,255,0.35)"
        strokeWidth="2"
        strokeLinecap="round"
      />
    </svg>
  );
}

// ─── SCREEN: Start ───────────────────────────────────────────────────
function StartScreen({ onStart }) {
  const [name, setName] = useState("");
  const [gender, setGender] = useState("Female");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit() {
    if (!name.trim()) return;
    setLoading(true);
    setError("");
    try {
      const r = await fetch(`${API}/start`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: name.trim(), gender }),
      });
      const d = await r.json();
      if (d.message) onStart({ name: name.trim(), gender });
      else setError(d.error || "Failed to start");
    } catch {
      setError("Cannot connect to API. Is the server running?");
    }
    setLoading(false);
  }

  return (
    <div className="card fade-in">
      <div className="heartbeat-glow" />

      <div className="card-heart">
        <HeartIcon size={54} />
        <span className="card-heart-text">Begin your compatibility journey</span>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      <div style={{ marginBottom: "1.3rem" }}>
        <div className="card-label">Your name</div>
        <input
          type="text"
          placeholder="What shall we call you?"
          value={name}
          onChange={(e) => setName(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleSubmit()}
        />
      </div>

      <div style={{ marginBottom: "1.8rem" }}>
        <div className="card-label">How you identify</div>
        <select value={gender} onChange={(e) => setGender(e.target.value)}>
          <option>Female</option>
          <option>Male</option>
          <option>Other</option>
        </select>
      </div>

      <div className="divider">
        <span className="divider-icon">♥</span>
      </div>

      <button
        className="btn btn-primary btn-full"
        onClick={handleSubmit}
        disabled={!name.trim() || loading}
      >
        {loading ? <span className="spinner" /> : <>Begin Session &nbsp;→</>}
      </button>

      <p style={{ textAlign: "center", fontSize: "0.72rem", color: "var(--muted)", marginTop: "1.1rem", letterSpacing: "0.04em" }}>
        Your answers are private &amp; never shared
      </p>
    </div>
  );
}

// ─── SCREEN: Question ────────────────────────────────────────────────
function QuestionScreen({ user, onFinish }) {
  const [qData, setQData] = useState(null);
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [chat, setChat] = useState([]);
  const [imageFile, setImageFile] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [imageUploaded, setImageUploaded] = useState(false);
  const [uploadingImage, setUploadingImage] = useState(false);
  const [imageAnalysis, setImageAnalysis] = useState(null);
  const textRef = useRef(null);

  useEffect(() => { fetchQuestion(); }, []);

  async function fetchQuestion() {
    setLoading(true);
    setError("");
    try {
      const r = await fetch(`${API}/question`);
      const d = await r.json();
      if (d.finished) { onFinish(); return; }
      setQData(d);
      setAnswer("");
      setTimeout(() => textRef.current?.focus(), 100);
    } catch { setError("Network error fetching question."); }
    setLoading(false);
  }

  async function submitAnswer() {
    if (!answer.trim()) return;
    setSubmitting(true);
    setError("");
    try {
      const r = await fetch(`${API}/answer`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ answer: answer.trim() }),
      });
      const d = await r.json();
      if (d.error) { setError(d.error); setSubmitting(false); return; }
      setChat((prev) => [...prev, { question: qData.question, answer: answer.trim() }]);
      if (d.finished) { onFinish(); return; }
      fetchQuestion();
    } catch { setError("Network error submitting answer."); }
    setSubmitting(false);
  }

  function handleImageChange(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    setImageFile(file);
    setImagePreview(URL.createObjectURL(file));
    setImageAnalysis(null);
    setImageUploaded(false);
  }

  async function uploadImage() {
    if (!imageFile) return;
    setUploadingImage(true);
    setError("");
    const form = new FormData();
    form.append("file", imageFile);
    try {
      const r = await fetch(`${API}/upload-image`, { method: "POST", body: form });
      if (!r.ok) { setError(`Upload failed: ${r.status} ${r.statusText}`); return; }
      const d = await r.json();
      if (d.error) setError(`Error: ${d.error}`);
      else if (d.status === "success") { setImageUploaded(true); setImageAnalysis(d.result); }
      else setError("Unexpected response from server");
    } catch (err) { setError(`Image upload failed: ${err.message}`); }
    setUploadingImage(false);
  }

  const levelPct = qData ? (qData.level_progress.current / qData.level_progress.total) * 100 : 0;

  return (
    <div style={{ width: "100%", maxWidth: 520 }}>
      <div className="card fade-in" style={{ marginBottom: "1rem" }}>
        <div className="card-label" style={{ marginBottom: "0.75rem" }}>Photo (optional)</div>
        <div className="image-zone">
          <input type="file" accept="image/*" onChange={handleImageChange} />
          {imagePreview ? (
            <img src={imagePreview} className="image-preview" alt="Preview" />
          ) : (
            <div style={{ color: "var(--muted)", fontSize: "0.88rem" }}>
              <div style={{ fontSize: "1.8rem", marginBottom: "0.25rem" }}>🌹</div>
              Tap to upload your photo
            </div>
          )}
        </div>
        {imageFile && !imageUploaded && (
          <button className="btn btn-ghost btn-full" style={{ marginTop: "0.75rem" }} onClick={uploadImage} disabled={uploadingImage}>
            {uploadingImage ? <span className="spinner" /> : "Analyse photo"}
          </button>
        )}
        {imageUploaded && (
          <>
            <div className="alert alert-success" style={{ marginTop: "0.75rem", marginBottom: "0.75rem" }}>
              Photo analysed successfully ✨
            </div>
            {imageAnalysis && (
              <div style={{ background: "var(--petal)", border: "1.5px solid var(--border)", borderRadius: "12px", padding: "1rem" }}>
                <div style={{ fontSize: "0.7rem", fontWeight: "700", letterSpacing: "0.14em", textTransform: "uppercase", color: "var(--rose-dark)", marginBottom: "0.85rem" }}>
                  ♥ Appearance Analysis
                </div>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "0.65rem", marginBottom: "0.5rem" }}>
                  {[{ label: "Face Shape", value: imageAnalysis.face }, { label: "Body Type", value: imageAnalysis.body }, { label: "Skin Tone", value: imageAnalysis.skin }, { label: "Score", value: `${imageAnalysis.score}/10`, accent: true }].map(({ label, value, accent }) => (
                    <div key={label} style={{ background: "var(--white)", border: "1.5px solid var(--border)", borderRadius: "8px", padding: "0.7rem" }}>
                      <div style={{ fontSize: "0.68rem", color: "var(--muted)", marginBottom: "0.3rem", textTransform: "uppercase", letterSpacing: "0.1em" }}>{label}</div>
                      <div style={{ fontSize: "0.95rem", color: accent ? "var(--rose-dark)" : "var(--text)", fontWeight: "700", textTransform: "capitalize" }}>{value}</div>
                    </div>
                  ))}
                </div>
                <div style={{ fontSize: "0.78rem", color: "var(--muted)", textAlign: "center", marginTop: "0.5rem" }}>
                  Compatibility Index: {imageAnalysis.score_percent}%
                </div>
              </div>
            )}
          </>
        )}
      </div>

      <div className="card fade-in">
        {error && <div className="alert alert-error">{error}</div>}
        {loading ? (
          <div style={{ textAlign: "center", padding: "2rem" }}>
            <span className="spinner" style={{ width: 28, height: 28, borderWidth: 3 }} />
          </div>
        ) : qData ? (
          <>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: "1rem" }}>
              <span className="level-badge"><span className="orb" />{qData.title}</span>
              <span style={{ fontSize: "0.76rem", color: "var(--muted)" }}>{qData.level_progress.current} / {qData.level_progress.total}</span>
            </div>
            <div className="progress-bar-wrap">
              <div className="progress-bar-fill" style={{ width: `${levelPct}%` }} />
            </div>
            <p className="question-text">{qData.question}</p>
            <textarea ref={textRef} placeholder="Share your heart…" value={answer} onChange={(e) => setAnswer(e.target.value)} onKeyDown={(e) => { if (e.key === "Enter" && e.ctrlKey) submitAnswer(); }} />
            <p style={{ fontSize: "0.72rem", color: "var(--muted)", marginTop: "0.4rem", marginBottom: "1rem" }}>Ctrl + Enter to submit</p>
            <button className="btn btn-primary btn-full" onClick={submitAnswer} disabled={!answer.trim() || submitting}>
              {submitting ? <span className="spinner" /> : "Submit →"}
            </button>
          </>
        ) : null}
      </div>

      {chat.length > 0 && (
        <div className="card fade-in" style={{ marginTop: "1rem" }}>
          <div className="card-label" style={{ marginBottom: "0.75rem" }}>Your answers so far</div>
          <div className="chat-history">
            {chat.map((item, i) => (
              <div className="chat-item" key={i}>
                <div className="chat-q">{item.question}</div>
                <div className="chat-a">{item.answer}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// ─── SCREEN: Report ──────────────────────────────────────────────────
function ReportScreen({ user, onRestart }) {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => { fetchReport(); }, []);

  async function fetchReport() {
    setLoading(true);
    setError("");
    try {
      const r = await fetch(`${API}/report`);
      const d = await r.json();
      if (d.error) { setError(d.error); setLoading(false); return; }
      setReport(d);
    } catch { setError("Failed to generate report."); }
    setLoading(false);
  }

  function extractScore(text) {
    const m = text?.match(/readiness score[^\d]*(\d+)/i);
    return m ? parseInt(m[1]) : null;
  }

  function parseSections(text) {
    if (!text) return [];
    const lines = text.split("\n").filter((l) => l.trim());
    const sections = [];
    let current = null;
    for (const line of lines) {
      if (/^\d+\.\s/.test(line) || /^#+\s/.test(line)) {
        if (current) sections.push(current);
        current = { title: line.replace(/^[\d.#\s]+/, "").trim(), body: "" };
      } else if (current) {
        current.body += (current.body ? " " : "") + line.trim();
      } else {
        sections.push({ title: "", body: line });
      }
    }
    if (current) sections.push(current);
    return sections;
  }

  if (loading) {
    return (
      <div className="card fade-in" style={{ maxWidth: 520, textAlign: "center", padding: "3rem" }}>
        <span className="spinner" style={{ width: 36, height: 36, borderWidth: 3, display: "block", margin: "0 auto 1.2rem" }} />
        <p style={{ color: "var(--muted)", fontFamily: "'Playfair Display', serif", fontStyle: "italic", fontSize: "1.1rem" }}>
          Crafting your soul profile…
        </p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="card fade-in" style={{ maxWidth: 520 }}>
        <div className="alert alert-error">{error}</div>
        <button className="btn btn-ghost" onClick={fetchReport}>Retry</button>
      </div>
    );
  }

  const score = extractScore(report?.summary);
  const sections = parseSections(report?.summary);

  return (
    <div style={{ width: "100%", maxWidth: 520 }} className="fade-in">
      <div className="card" style={{ marginBottom: "1rem", textAlign: "center" }}>
        <div className="heartbeat-glow" />
        <div style={{ fontFamily: "'Playfair Display', serif", fontSize: "0.75rem", letterSpacing: "0.18em", textTransform: "uppercase", color: "var(--muted)", marginBottom: "0.5rem" }}>
          Compatibility Report
        </div>
        <div style={{ fontFamily: "'Playfair Display', serif", fontSize: "1.75rem", fontWeight: 700, color: "var(--text)" }}>
          {report?.name || user?.name}
        </div>
        {score !== null && (
          <>
            <div style={{ display: "flex", justifyContent: "center", marginTop: "1.4rem" }}>
              <div className="score-ring">{score}</div>
            </div>
            <p style={{ fontSize: "0.75rem", color: "var(--muted)", marginTop: "0.6rem", letterSpacing: "0.06em" }}>
              Relationship Readiness Score / 10
            </p>
          </>
        )}
      </div>

      {sections.length > 0
        ? sections.map((s, i) => s.body ? (
            <div className="report-section" key={i}>
              {s.title && <h3>{s.title}</h3>}
              <p style={{ fontSize: "0.91rem", color: "#5a2020", lineHeight: 1.7 }}>{s.body}</p>
            </div>
          ) : null)
        : (
          <div className="report-section">
            <p style={{ fontSize: "0.91rem", color: "#5a2020", lineHeight: 1.7 }}>{report?.summary}</p>
          </div>
        )
      }

      <button className="btn btn-ghost btn-full" style={{ marginTop: "1rem" }} onClick={onRestart}>
        Start over
      </button>
    </div>
  );
}

// ─── APP ROOT ────────────────────────────────────────────────────────
export default function App() {
  const [screen, setScreen] = useState("start");
  const [user, setUser] = useState(null);

  function handleStart(u) { setUser(u); setScreen("questions"); }
  function handleRestart() { setUser(null); setScreen("start"); }

  return (
    <>
      <style>{css}</style>
      <PetalCanvas />
      <div className="app">
        <div className="header">
          <div className="header-ornament">
            <span />
            <svg width="14" height="13" viewBox="0 0 14 13" fill="none">
              <path d="M7 12s-5.5-3.7-5.5-6.6a3 3 0 0 1 5.5-.7 3 3 0 0 1 5.5.7C12.5 8.3 7 12 7 12z" fill="#c0394b" opacity="0.7" />
            </svg>
            <span />
          </div>
          <h1>SoulMate AI</h1>
          <p className="header-sub">Adaptive Compatibility Engine</p>
        </div>

        {screen === "start" && <StartScreen onStart={handleStart} />}
        {screen === "questions" && <QuestionScreen user={user} onFinish={() => setScreen("report")} />}
        {screen === "report" && <ReportScreen user={user} onRestart={handleRestart} />}

        {screen === "start" && (
          <p className="footer-quote">
            "The best love is the kind that awakens the soul and makes us reach for more."
          </p>
        )}
      </div>
    </>
  );
}