// Small reusable compatibility-breakdown visual.
export default function CompatBars({ breakdown }) {
  if (!breakdown) return null;
  return (
    <div style={{ marginTop: "0.6rem" }}>
      {Object.entries(breakdown).map(([label, value]) => (
        <div className="bar-row" key={label}>
          <span className="label">{label}</span>
          <span className="bar"><span style={{ width: `${value}%` }} /></span>
          <span style={{ width: 34, textAlign: "right" }}>{Math.round(value)}</span>
        </div>
      ))}
    </div>
  );
}
