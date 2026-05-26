"use client";
import Link from "next/link";
import { useAuth } from "@/hooks/useAuth";
import { LogOut, LayoutDashboard, Settings, Shield } from "lucide-react";

export default function Navbar() {
  const { user, logout } = useAuth();

  return (
    <nav className="bg-white border-b border-gray-200 px-6 py-3 flex items-center justify-between sticky top-0 z-50">
      <Link href="/dashboard" className="flex items-center gap-2">
        <LayoutDashboard className="w-6 h-6 text-blue-600" />
        <span className="text-lg font-bold text-gray-900">Student Dashboard</span>
      </Link>
      {user && (
        <div className="flex items-center gap-4">
          <span className="text-sm text-gray-600">{user.full_name}</span>
          <Link href="/dashboard/settings" className="text-gray-500 hover:text-gray-700">
            <Settings className="w-5 h-5" />
          </Link>
          {user.role === "admin" && (
            <Link href="/admin" className="text-gray-500 hover:text-gray-700">
              <Shield className="w-5 h-5" />
            </Link>
          )}
          <button onClick={logout} className="text-gray-500 hover:text-red-600">
            <LogOut className="w-5 h-5" />
          </button>
        </div>
      )}
    </nav>
  );
}
