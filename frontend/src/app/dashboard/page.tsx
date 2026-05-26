"use client";
import { useState } from "react";
import { useClassrooms, useCreateClassroom } from "@/hooks/useClassroom";
import ClassOverviewCard from "@/components/ClassOverviewCard";
import { Plus } from "lucide-react";

export default function DashboardPage() {
  const { data: classrooms, isLoading } = useClassrooms();
  const createClassroom = useCreateClassroom();
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ name: "", academic_year: "", grade_level: "" });

  const handleCreate = () => {
    if (!form.name.trim()) return;
    createClassroom.mutate(form, { onSuccess: () => { setShowForm(false); setForm({ name: "", academic_year: "", grade_level: "" }); } });
  };

  if (isLoading) return <div className="text-gray-500">Loading...</div>;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900">My Classes</h1>
        <button
          onClick={() => setShowForm(true)}
          className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-700"
        >
          <Plus className="w-4 h-4" /> New Class
        </button>
      </div>

      {showForm && (
        <div className="bg-white rounded-lg border border-gray-200 p-6 mb-6">
          <h3 className="text-sm font-semibold text-gray-900 mb-3">Create Classroom</h3>
          <div className="grid grid-cols-3 gap-3">
            <input
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              placeholder="Class name (e.g., Class 10-A)"
              className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
            />
            <input
              value={form.academic_year}
              onChange={(e) => setForm({ ...form, academic_year: e.target.value })}
              placeholder="Academic year (e.g., 2025-2026)"
              className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
            />
            <input
              value={form.grade_level}
              onChange={(e) => setForm({ ...form, grade_level: e.target.value })}
              placeholder="Grade level (e.g., Grade 10)"
              className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
            />
          </div>
          <div className="flex gap-2 mt-3">
            <button onClick={handleCreate} disabled={createClassroom.isPending} className="px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-700 disabled:opacity-50">
              {createClassroom.isPending ? "Creating..." : "Create"}
            </button>
            <button onClick={() => setShowForm(false)} className="px-4 py-2 border border-gray-300 text-sm rounded-lg hover:bg-gray-50">
              Cancel
            </button>
          </div>
        </div>
      )}

      {classrooms?.length === 0 ? (
        <div className="text-center py-12 text-gray-500">
          <p className="text-lg mb-2">No classes yet</p>
          <p className="text-sm">Create a class to get started</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {classrooms?.map((c: { id: number; name: string; academic_year?: string; grade_level?: string; student_count: number }) => (
            <ClassOverviewCard key={c.id} classroom={c} />
          ))}
        </div>
      )}
    </div>
  );
}
