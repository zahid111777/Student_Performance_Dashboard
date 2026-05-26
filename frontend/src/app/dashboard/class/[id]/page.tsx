"use client";
import { use, useState } from "react";
import { useClassroom, useClassAnalytics, useAtRisk, useSubjects, useDistribution } from "@/hooks/useClassroom";
import { useStudents, useCreateStudent } from "@/hooks/useStudents";
import GradeDistributionChart from "@/components/GradeDistributionChart";
import ClassTrendChart from "@/components/ClassTrendChart";
import SubjectComparisonChart from "@/components/SubjectComparisonChart";
import AtRiskTable from "@/components/AtRiskTable";
import GradeEntryForm from "@/components/GradeEntryForm";
import Link from "next/link";
import api from "@/lib/api";
import { Plus, Brain, Users } from "lucide-react";

export default function ClassDashboardPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const classroomId = parseInt(id);
  const { data: classroom } = useClassroom(classroomId);
  const { data: analytics } = useClassAnalytics(classroomId);
  const { data: atRisk } = useAtRisk(classroomId);
  const { data: subjects } = useSubjects(classroomId);
  const { data: students } = useStudents(classroomId);
  const createStudent = useCreateStudent(classroomId);

  const [selectedSubject, setSelectedSubject] = useState<number>(0);
  const { data: distribution } = useDistribution(classroomId, selectedSubject);
  const [showStudentForm, setShowStudentForm] = useState(false);
  const [newStudent, setNewStudent] = useState({ student_name: "", roll_number: "", gender: "" });
  const [classSummary, setClassSummary] = useState<string | null>(null);
  const [summaryLoading, setSummaryLoading] = useState(false);

  const handleAddStudent = () => {
    if (!newStudent.student_name.trim()) return;
    createStudent.mutate(newStudent, { onSuccess: () => { setShowStudentForm(false); setNewStudent({ student_name: "", roll_number: "", gender: "" }); } });
  };

  const generateSummary = async () => {
    setSummaryLoading(true);
    try {
      const res = await api.post(`/insights/class/${classroomId}`);
      setClassSummary(res.data.summary);
    } catch {
      setClassSummary("Failed to generate summary");
    } finally {
      setSummaryLoading(false);
    }
  };

  // Set first subject when loaded
  if (subjects?.length && !selectedSubject) {
    setSelectedSubject(subjects[0].id);
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{classroom?.name}</h1>
          <p className="text-sm text-gray-500">{classroom?.grade_level} · {classroom?.academic_year}</p>
        </div>
        <div className="flex gap-2">
          <button onClick={() => setShowStudentForm(!showStudentForm)} className="flex items-center gap-2 px-3 py-2 border border-gray-300 rounded-lg text-sm hover:bg-gray-50">
            <Plus className="w-4 h-4" /> Add Student
          </button>
          <Link href="/dashboard/import" className="flex items-center gap-2 px-3 py-2 border border-gray-300 rounded-lg text-sm hover:bg-gray-50">
            Import Grades
          </Link>
          <button onClick={generateSummary} disabled={summaryLoading} className="flex items-center gap-2 px-3 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700 disabled:opacity-50">
            <Brain className="w-4 h-4" /> {summaryLoading ? "Generating..." : "AI Summary"}
          </button>
        </div>
      </div>

      {/* Stats row */}
      {analytics && (
        <div className="grid grid-cols-4 gap-4">
          <div className="bg-white rounded-lg border border-gray-200 p-4">
            <p className="text-3xl font-bold text-gray-900">{analytics.student_count}</p>
            <p className="text-xs text-gray-500">Students</p>
          </div>
          <div className="bg-white rounded-lg border border-gray-200 p-4">
            <p className="text-3xl font-bold text-blue-600">{analytics.class_average}%</p>
            <p className="text-xs text-gray-500">Class Average</p>
          </div>
          <div className="bg-white rounded-lg border border-gray-200 p-4">
            <p className="text-3xl font-bold text-green-600">{analytics.pass_rate}%</p>
            <p className="text-xs text-gray-500">Pass Rate</p>
          </div>
          <div className="bg-white rounded-lg border border-gray-200 p-4">
            <p className="text-3xl font-bold text-red-600">{atRisk?.length ?? 0}</p>
            <p className="text-xs text-gray-500">At Risk</p>
          </div>
        </div>
      )}

      {/* AI Summary */}
      {classSummary && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
          <h3 className="text-sm font-semibold text-blue-900 mb-2">AI Class Summary</h3>
          <p className="text-sm text-blue-800 whitespace-pre-wrap">{classSummary}</p>
        </div>
      )}

      {/* Add Student Form */}
      {showStudentForm && (
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h3 className="text-sm font-semibold text-gray-900 mb-3">Add Student</h3>
          <div className="grid grid-cols-3 gap-3">
            <input value={newStudent.student_name} onChange={(e) => setNewStudent({ ...newStudent, student_name: e.target.value })} placeholder="Student name" className="px-3 py-2 border border-gray-300 rounded-lg text-sm" />
            <input value={newStudent.roll_number} onChange={(e) => setNewStudent({ ...newStudent, roll_number: e.target.value })} placeholder="Roll number" className="px-3 py-2 border border-gray-300 rounded-lg text-sm" />
            <select value={newStudent.gender} onChange={(e) => setNewStudent({ ...newStudent, gender: e.target.value })} className="px-3 py-2 border border-gray-300 rounded-lg text-sm">
              <option value="">Gender</option>
              <option value="male">Male</option>
              <option value="female">Female</option>
              <option value="other">Other</option>
            </select>
          </div>
          <button onClick={handleAddStudent} disabled={createStudent.isPending} className="mt-3 px-4 py-2 bg-blue-600 text-white text-sm rounded-lg">
            {createStudent.isPending ? "Adding..." : "Add Student"}
          </button>
        </div>
      )}

      {/* Charts */}
      <div className="grid grid-cols-2 gap-6">
        <div>
          {subjects?.length > 0 && (
            <div className="mb-2">
              <select value={selectedSubject} onChange={(e) => setSelectedSubject(parseInt(e.target.value))} className="px-3 py-1 border border-gray-300 rounded-lg text-sm">
                {subjects.map((s: { id: number; name: string }) => (
                  <option key={s.id} value={s.id}>{s.name}</option>
                ))}
              </select>
            </div>
          )}
          <GradeDistributionChart data={distribution || { buckets: [], counts: [] }} />
        </div>
        <ClassTrendChart data={analytics?.trend || []} />
      </div>

      <SubjectComparisonChart data={analytics?.subject_comparison || []} />

      {/* At-risk */}
      <AtRiskTable students={atRisk || []} />

      {/* Top/Bottom students */}
      {analytics && (
        <div className="grid grid-cols-2 gap-6">
          <div className="bg-white rounded-lg border border-gray-200 p-6">
            <h3 className="text-sm font-semibold text-gray-900 mb-3">Top 5 Students</h3>
            {analytics.top_students?.map((s: { student_id: number; student_name: string; average: number }, i: number) => (
              <div key={s.student_id} className="flex items-center justify-between py-2 border-b border-gray-100">
                <Link href={`/dashboard/student/${s.student_id}`} className="text-sm hover:text-blue-600">
                  #{i + 1} {s.student_name}
                </Link>
                <span className="text-sm font-medium text-green-600">{s.average}%</span>
              </div>
            ))}
          </div>
          <div className="bg-white rounded-lg border border-gray-200 p-6">
            <h3 className="text-sm font-semibold text-gray-900 mb-3">Bottom 5 Students</h3>
            {analytics.bottom_students?.map((s: { student_id: number; student_name: string; average: number }, i: number) => (
              <div key={s.student_id} className="flex items-center justify-between py-2 border-b border-gray-100">
                <Link href={`/dashboard/student/${s.student_id}`} className="text-sm hover:text-blue-600">
                  #{i + 1} {s.student_name}
                </Link>
                <span className="text-sm font-medium text-red-600">{s.average}%</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Grade entry & Student list */}
      <div className="grid grid-cols-2 gap-6">
        {subjects?.length > 0 && students?.length > 0 && (
          <GradeEntryForm classroomId={classroomId} subjects={subjects} students={students} />
        )}
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h3 className="text-sm font-semibold text-gray-900 mb-3 flex items-center gap-2">
            <Users className="w-4 h-4" /> All Students ({students?.length ?? 0})
          </h3>
          <div className="space-y-1 max-h-64 overflow-y-auto">
            {students?.map((s: { id: number; student_name: string; roll_number?: string }) => (
              <Link key={s.id} href={`/dashboard/student/${s.id}`} className="flex items-center justify-between py-1.5 px-2 rounded hover:bg-gray-50 text-sm">
                <span>{s.student_name}</span>
                {s.roll_number && <span className="text-xs text-gray-400">{s.roll_number}</span>}
              </Link>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
