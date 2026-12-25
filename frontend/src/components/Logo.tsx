import React from "react";

interface LogoProps {
  compact?: boolean;
}

export const Logo: React.FC<LogoProps> = ({ compact = false }) => {
  return (
    <div className="flex items-center gap-2.5 select-none">
      <div className="w-8 h-8 rounded-md bg-[#151D2B] border border-[#263244] flex items-center justify-center">
        <svg
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          aria-hidden="true"
        >
          <path
            d="M5 5L19 19M19 5L5 19"
            stroke="#6366F1"
            strokeWidth="2.5"
            strokeLinecap="round"
          />
          <circle cx="12" cy="12" r="2.2" fill="#38BDF8" />
        </svg>
      </div>
      {!compact && (
        <div className="leading-tight">
          <span className="text-base font-semibold tracking-tight text-[#F1F5F9]">
            Invariant<span className="text-[#6366F1]">X</span>
          </span>
          <span className="block text-[10px] uppercase tracking-wider text-[#94A3B8]">
            v1.0 · Security Review
          </span>
        </div>
      )}
    </div>
  );
};
