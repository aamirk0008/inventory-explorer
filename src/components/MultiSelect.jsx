import { useEffect, useRef, useState } from "react";

export default function MultiSelect({ label, options, value, onChange }) {
  const [open, setOpen] = useState(false);
  const ref = useRef(null);
  useEffect(() => {
    const h = (e) => ref.current && !ref.current.contains(e.target) && setOpen(false);
    document.addEventListener("mousedown", h);
    return () => document.removeEventListener("mousedown", h);
  }, []);
  const toggle = (o) => onChange(value.includes(o) ? value.filter((v) => v !== o) : [...value, o]);
  const text = value.length === 0 ? label : value.length <= 2 ? `${label}: ${value.join(", ")}` : `${label}: ${value.length} selected`;
  return (
    <div className="relative" ref={ref}>
      <button type="button" onClick={() => setOpen(!open)}
        className={`rounded-full border px-3 py-1.5 text-sm whitespace-nowrap ${value.length ? "border-blue-500 bg-blue-50 text-blue-800" : "border-slate-300 bg-white text-slate-700"}`}>
        {value.length ? "✓ " : ""}{text} ▾
      </button>
      {open && (
        <div className="absolute z-20 mt-1 max-h-72 w-60 overflow-auto rounded-lg border bg-white p-2 shadow-lg">
          {options.map((o) => (
            <label key={o} className="flex cursor-pointer items-center gap-2 rounded px-2 py-1 text-sm hover:bg-slate-50">
              <input type="checkbox" checked={value.includes(o)} onChange={() => toggle(o)} /> {o}
            </label>
          ))}
          {value.length > 0 && <button className="mt-1 w-full text-left px-2 text-xs text-blue-700" onClick={() => onChange([])}>Clear this filter</button>}
        </div>
      )}
    </div>
  );
}
