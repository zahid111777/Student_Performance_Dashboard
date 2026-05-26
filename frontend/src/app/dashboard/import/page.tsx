"use client";
import { useState } from "react";
import { useClassrooms } from "@/hooks/useClassroom";
import CSVImporter from "@/components/CSVImporter";
import { useQueryClient } from "@tanstack/react-query";

export default function ImportPage() {
  const { data: classrooms } = useClassrooms();
  const [selectedClassroom, setSelectedClassroom] = useState<number>(0);
  const qc = useQueryClient();

  return (
    <div className="max-w-3xl">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Import Grades</h1>
      <div className="mb-4">
        <label className="text-sm font-medium text-gray-700">Select Classroom</label>
        <select
          value={selectedClassroom}
          onChange={(e) => setSelectedClassroom(parseInt(e.target.value))}
          className="w-full mt-1 px-3 py-2 border border-gray-300 rounded-lg text-sm"
        >
          <option value={0}>Choose a classroom...</option>
          {classrooms?.map((c: { id: number; name: string }) => (
            <option key={c.id} value={c.id}>{c.name}</option>
          ))}
        </select>
      </div>

      {selectedClassroom > 0 ? (
        <CSVImporter
          classroomId={selectedClassroom}
          onImportComplete={() => {
            qc.invalidateQueries({ queryKey: ["classAnalytics", selectedClassroom] });
            qc.invalidateQueries({ queryKey: ["students", selectedClassroom] });
          }}
        />
      ) : (
        <div className="text-center py-12 text-gray-500 bg-white rounded-lg border border-gray-200">
          <p>Select a classroom to import grades</p>
        </div>
      )}

      <div className="mt-8 bg-white rounded-lg border border-gray-200 p-6">
        <h3 className="text-sm font-semibold text-gray-900 mb-3">Accepted CSV Formats</h3>
        <div className="grid grid-cols-2 gap-6 text-xs text-gray-600">
          <div>
            <p className="font-medium mb-1">Format A: Wide (student × subject)</p>
            <code className="block bg-gray-50 p-2 rounded">
              student_name, roll_no, Math, English, Science<br />
              John Doe, 101, 85, 72, 90<br />
              Jane Smith, 102, 92, 88, 78
            </code>
          </div>
          <div>
            <p className="font-medium mb-1">Format B: Long</p>
            <code className="block bg-gray-50 p-2 rounded">
              student_name, subject, assessment, marks, max_marks<br />
              John Doe, Math, Midterm, 85, 100<br />
              John Doe, English, Midterm, 72, 100
            </code>
          </div>
        </div>
      </div>
    </div>
  );
}
