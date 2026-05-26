"use client";
import { useState } from "react";
import { useAddNote } from "@/hooks/useStudents";

export default function TeacherNoteInput({ studentId }: { studentId: number }) {
  const [content, setContent] = useState("");
  const [noteType, setNoteType] = useState("observation");
  const addNote = useAddNote();

  const handleSubmit = () => {
    if (!content.trim()) return;
    addNote.mutate(
      { student_id: studentId, content: content.trim(), note_type: noteType },
      { onSuccess: () => setContent("") }
    );
  };

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6">
      <h3 className="text-sm font-semibold text-gray-900 mb-3">Add Note</h3>
      <select
        value={noteType}
        onChange={(e) => setNoteType(e.target.value)}
        className="w-full mb-2 px-3 py-2 border border-gray-300 rounded-lg text-sm"
      >
        <option value="observation">Observation</option>
        <option value="intervention">Intervention</option>
        <option value="parent_contact">Parent Contact</option>
        <option value="positive">Positive</option>
      </select>
      <textarea
        value={content}
        onChange={(e) => setContent(e.target.value)}
        placeholder="Write a note about this student..."
        className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm resize-none"
        rows={3}
      />
      <button
        onClick={handleSubmit}
        disabled={!content.trim() || addNote.isPending}
        className="mt-2 px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-700 disabled:opacity-50"
      >
        {addNote.isPending ? "Saving..." : "Save Note"}
      </button>
    </div>
  );
}
