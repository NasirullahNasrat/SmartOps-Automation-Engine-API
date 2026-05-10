import React from "react";
import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  Activity,
  Brain,
  FileText,
  BarChart3,
  Settings2,
  Play,
  UserPlus,
} from "lucide-react";

const navItems = [
  { to: "/", icon: LayoutDashboard, label: "Overview", end: true },
  { to: "/workflows", icon: Activity, label: "Workflows" },
  { to: "/trigger", icon: Play, label: "Trigger Actions" },
  { to: "/ai-insights", icon: Brain, label: "AI Insights" },
  { to: "/logs", icon: FileText, label: "Automation Logs" },
  { to: "/analytics", icon: BarChart3, label: "Analytics" },
  { to: "/users", icon: UserPlus, label: "Users" },
];

interface LayoutProps {
  children: React.ReactNode;
}

export default function Layout({ children }: LayoutProps) {
  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <aside className="w-64 bg-white border-r border-gray-200 flex flex-col">
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center">
              <Settings2 className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-lg font-bold text-gray-900">SmartOps</h1>
              <p className="text-xs text-gray-500">Automation Engine</p>
            </div>
          </div>
        </div>

        <nav className="flex-1 p-4 space-y-1">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-indigo-50 text-indigo-700"
                    : "text-gray-600 hover:bg-gray-100 hover:text-gray-900"
                }`
              }
            >
              <item.icon className="w-5 h-5" />
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div className="p-4 border-t border-gray-200 space-y-2">
          <div className="flex items-center gap-3 px-3 py-2 text-xs text-gray-500">
            <div className="w-2 h-2 rounded-full bg-green-500" />
            System Online
          </div>
          <div className="px-3 pt-1 text-[10px] text-gray-400 border-t border-gray-100">
            Built by <span className="font-medium text-gray-500">Nasirullah Nasrat</span>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-auto">
        <div className="p-8">{children}</div>
      </main>
    </div>
  );
}
