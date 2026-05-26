"use client";
import { useState } from "react";
import api from "@/lib/api";
import { useQueryClient } from "@tanstack/react-query";

interface Props {
  classroomId: number;
  subjects: { id: number; name: string }[];
  students: { id: number; student_name: string }[];
}

export default function GradeEntryForm({ classroomId, subjects, students }: Props) {
  const qc = useQueryClient();
  const [form, setForm] = useState({
    student_id: "",
    subject_id: "",
    assessment_name: "",
    assessment_type: "assignment",
    marks_obtained: "",
    max_marks: "100",
    grade_date: new Date().toISOString().split("T")[0],
  });
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setMessage("");
    try {
      await api.post("/grades", {
        student_id: parseInt(form.student_id),
        subject_id: parseInt(form.subject_id),
        assessment_name: form.assessment_name,
        assessment_type: form.assessment_type,
        marks_obtained: parseFloat(form.marks_obtained),
        max_marks: parseFloat(form.max_marks),
        grade_date: form.grade_date,
      });
      setMessage("Grade saved!");
      setForm((prev) => ({ ...prev, marks_obtained: "", assessment_name: "" }));
      qc.invalidateQueries({ queryKey: ["classAnalytics", classroomId] });
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || "Failed to save grade";
      setMessage(msg);
    } finally {
      setSaving(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="bg-white rounded-lg border border-gray-200 p-6 space-y-3">
      <h3 className="text-sm font-semibold text-gray-900 mb-2">Add Grade</h3>
      <div className="grid grid-cols-2 gap-3">
        <select
          value={form.student_id}
          onChange={(e) => setForm({ ...form, student_id: e.target.value })}
          required
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
        >
          <option value="">Select Student</option>
          {students.map((s) => (
            <option key={s.id} value={s.id}>{s.student_name}</option>
          ))}
        </select>
        <select
          value={form.subject_id}
          onChange={(e) => setForm({ ...form, subject_id: e.target.value })}
          required
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
        >
          <option value="">Select Subject</option>
          {subjects.map((s) => (
            <option key={s.id} value={s.id}>{s.name}</option>
          ))}
        </select>
        <input
          value={form.assessment_name}
          onChange={(e) => setForm({ ...form, assessment_name: e.target.value })}
          placeholder="Assessment name"
          required
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
        />
        <select
          value={form.assessment_type}
          onChange={(e) => setForm({ ...form, assessment_type: e.target.value })}
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
        >
          <option value="assignment">Assignment</option>
          <option value="quiz">Quiz</option>
          <option value="midterm">Midterm</option>
          <option value="final">Final</option>
          <option value="project">Project</option>
        </select>
        <input
          type="number"
          value={form.marks_obtained}
          onChange={(e) => setForm({ ...form, marks_obtained: e.target.value })}
          placeholder="Marks obtained"
          required
          min="0"
          step="0.5"
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
        />
        <input
          type="number"
          value={form.max_marks}
          onChange={(e) => setForm({ ...form, max_marks: e.target.value })}
          placeholder="Max marks"
          required
          min="1"
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
        />
      </div>
      <input
        type="date"
        value={form.grade_date}
        onChange={(e) => setForm({ ...form, grade_date: e.target.value })}
        className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
      />
      <button
        type="submit"
        disabled={saving}
        className="w-full px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-700 disabled:opacity-50"
      >
        {saving ? "Saving..." : "Save Grade"}
      </button>
      {message && <p className="text-sm text-center text-gray-600">{message}</p>}
    </form>
  );
}
