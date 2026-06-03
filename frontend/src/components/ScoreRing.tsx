"use client";

interface Props {
  score: number;
  label: string;
  color: string;
}

const COLOR_MAP: Record<string, { stroke: string; bg: string; text: string }> = {
  green: { stroke: "#22c55e", bg: "bg-green-50", text: "text-green-700" },
  blue: { stroke: "#3b82f6", bg: "bg-blue-50", text: "text-blue-700" },
  yellow: { stroke: "#eab308", bg: "bg-yellow-50", text: "text-yellow-700" },
  orange: { stroke: "#f97316", bg: "bg-orange-50", text: "text-orange-700" },
  red: { stroke: "#ef4444", bg: "bg-red-50", text: "text-red-700" },
};

export default function ScoreRing({ score, label, color }: Props) {
  const c = COLOR_MAP[color] || COLOR_MAP.blue;
  const radius = 54;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;

  return (
    <div className="flex flex-col items-center gap-2">
      <div className="relative w-36 h-36">
        <svg className="w-full h-full -rotate-90" viewBox="0 0 128 128">
          <circle cx="64" cy="64" r={radius} fill="none" stroke="#e5e7eb" strokeWidth="10" />
          <circle
            cx="64"
            cy="64"
            r={radius}
            fill="none"
            stroke={c.stroke}
            strokeWidth="10"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            strokeLinecap="round"
            style={{ transition: "stroke-dashoffset 1s ease" }}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-3xl font-bold text-gray-800">{score}</span>
          <span className="text-xs text-gray-500">/ 100</span>
        </div>
      </div>
      <span className={`px-3 py-1 rounded-full text-sm font-semibold ${c.bg} ${c.text}`}>
        {label}
      </span>
    </div>
  );
}
