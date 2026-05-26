"use client";
import { use, useState } from "react";
import { useStudentAnalytics, useStudentNotes } from "@/hooks/useStudents";
import StudentProfileCard from "@/components/StudentProfileCard";
import StudentRadarChart from "@/components/StudentRadarChart";
import GradeHistoryTable from "@/components/GradeHistoryTable";
import TeacherNoteInput from "@/components/TeacherNoteInput";
import InterventionCard from "@/components/InterventionCard";
import api from "@/lib/api";
import { Brain, FileText, Download } from "lucide-react";
import { formatDate } from "@/lib/utils";

export default function StudentProfilePage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const studentId = parseInt(id);
  const { data: analytics, isLoading } = useStudentAnalytics(studentId);
  const { data: notes } = useStudentNotes(studentId);

  const [report, setReport] = useState<string | null>(null);
  const [reportLoading, setReportLoading] = useState(false);
  const [intervention, setIntervention] = useState<{ interventions: string; provider_used: string } | null>(null);
  const [interventionLoading, setInterventionLoading] = useState(false);

  const generateReport = async () => {
    setReportLoading(true);
    try {
      const res = await api.post(`/insights/student/${studentId}/report`);
      setReport(res.data.report);
    } catch {
      setReport("Failed to generate report");
    } finally {
      setReportLoading(false);
    }
  };

  const generateIntervention = async () => {
    setInterventionLoading(true);
    try {
      const res = await api.post(`/insights/student/${studentId}/intervention`);
      setIntervention(res.data);
    } catch {
      setIntervention({ interventions: "Failed to generate intervention suggestions", provider_used: "" });
    } finally {
      setInterventionLoading(false);
    }
  };

  const downloadPDF = () => {
    window.open(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/export/student/${studentId}/report?token=${localStorage.getItem("access_token")}`, "_blank");
  };

  if (isLoading) return <div className="text-gray-500">Loading...</div>;
  if (!analytics) return <div className="text-gray-500">Student not found</div>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">{analytics.student_name}</h1>
        <div className="flex gap-2">
          <button onClick={generateReport} disabled={reportLoading} className="flex items-center gap-2 px-3 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700 disabled:opacity-50">
            <FileText className="w-4 h-4" /> {reportLoading ? "Generating..." : "Parent Report"}
          </button>
          <button onClick={generateIntervention} disabled={interventionLoading} className="flex items-center gap-2 px-3 py-2 border border-blue-600 text-blue-600 rounded-lg text-sm hover:bg-blue-50 disabled:opacity-50">
            <Brain className="w-4 h-4" /> {interventionLoading ? "..." : "Intervention Ideas"}
          </button>
          <button onClick={downloadPDF} className="flex items-center gap-2 px-3 py-2 border border-gray-300 rounded-lg text-sm hover:bg-gray-50">
            <Download className="w-4 h-4" /> PDF
          </button>
        </div>
      </div>

      <StudentProfileCard student={analytics} />

      <div className="grid grid-cols-2 gap-6">
        <StudentRadarChart data={analytics.subject_profile || []} />
        <GradeHistoryTable grades={analytics.trend || []} />
      </div>

      {report && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
          <h3 className="text-sm font-semibold text-blue-900 mb-2">AI Parent Report</h3>
          <div className="text-sm text-blue-800 whitespace-pre-wrap">{report}</div>
        </div>
      )}

      {intervention && (
        <InterventionCard content={intervention.interventions} provider={intervention.provider_used} />
      )}

      <div className="grid grid-cols-2 gap-6">
        <TeacherNoteInput studentId={studentId} />
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h3 className="text-sm font-semibold text-gray-900 mb-3">Teacher Notes</h3>
          {notes?.length === 0 && <p className="text-sm text-gray-500">No notes yet</p>}
          <div className="space-y-3 max-h-64 overflow-y-auto">
            {notes?.map((n: { id: number; content: string; note_type: string; created_at: string }) => (
              <div key={n.id} className="border-b border-gray-100 pb-2">
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-xs px-2 py-0.5 bg-gray-100 rounded-full capitalize">{n.note_type}</span>
                  <span className="text-xs text-gray-400">{formatDate(n.created_at)}</span>
                </div>
                <p className="text-sm text-gray-700">{n.content}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
