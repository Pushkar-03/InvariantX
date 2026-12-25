import React from "react";
import { NavLink, Outlet } from "react-router-dom";
import {
  LayoutDashboard,
  FileCode2,
  History,
  ShieldCheck,
} from "lucide-react";
import { Logo } from "../components/Logo";

const navItems = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard, end: true },
  { to: "/review/new", label: "New Review", icon: FileCode2, end: false },
  { to: "/history", label: "Review History", icon: History, end: false },
];

export const AppLayout: React.FC = () => {
  return (
    <div className="min-h-screen flex bg-[#0B0F17] text-[#F1F5F9]">
      {/* Sidebar */}
      <aside className="w-60 shrink-0 bg-[#101722] border-r border-[#263244] flex flex-col">
        <div className="h-16 px-4 flex items-center border-b border-[#263244]">
          <Logo />
        </div>

        <nav className="flex-1 p-3 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3 py-2.5 rounded-md text-sm font-medium transition-colors ${
                    isActive
                      ? "bg-[#6366F1]/15 text-[#F1F5F9] border border-[#6366F1]/40"
                      : "text-[#94A3B8] hover:text-[#F1F5F9] hover:bg-[#151D2B]"
                  }`
                }
              >
                <Icon className="w-4 h-4 text-[#38BDF8]" />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        <div className="p-4 border-t border-[#263244] text-xs text-[#94A3B8] space-y-1">
          <div className="flex items-center gap-1.5 text-[#F1F5F9] font-medium">
            <ShieldCheck className="w-3.5 h-3.5 text-[#22C55E]" />
            <span>Static + Local AI</span>
          </div>
          <p className="leading-relaxed">
            Detect · Reason · Remediate · Verify
          </p>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <main className="flex-1 p-6 overflow-y-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
