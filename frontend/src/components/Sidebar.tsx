"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useClassrooms } from "@/hooks/useClassroom";
import { cn } from "@/lib/utils";
import { BookOpen, Upload, Plus } from "lucide-react";

export default function Sidebar() {
  const pathname = usePathname();
  const { data: classrooms } = useClassrooms();

  return (
    <aside className="w-64 bg-white border-r border-gray-200 min-h-[calc(100vh-57px)] p-4">
      <div className="mb-6">
        <Link
          href="/dashboard"
          className={cn(
            "flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition",
            pathname === "/dashboard" ? "bg-blue-50 text-blue-700" : "text-gray-700 hover:bg-gray-100"
          )}
        >
          <BookOpen className="w-4 h-4" /> My Classes
        </Link>
        <Link
          href="/dashboard/import"
          className={cn(
            "flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition mt-1",
            pathname === "/dashboard/import" ? "bg-blue-50 text-blue-700" : "text-gray-700 hover:bg-gray-100"
          )}
        >
          <Upload className="w-4 h-4" /> Import Grades
        </Link>
      </div>
      <div>
        <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2 px-3">Classes</h3>
        {classrooms?.map((c: { id: number; name: string; student_count: number }) => (
          <Link
            key={c.id}
            href={`/dashboard/class/${c.id}`}
            className={cn(
              "flex items-center justify-between px-3 py-2 rounded-lg text-sm transition mb-1",
              pathname === `/dashboard/class/${c.id}` ? "bg-blue-50 text-blue-700 font-medium" : "text-gray-600 hover:bg-gray-100"
            )}
          >
            <span className="truncate">{c.name}</span>
            <span className="text-xs text-gray-400">{c.student_count}</span>
          </Link>
        ))}
      </div>
    </aside>
  );
}
