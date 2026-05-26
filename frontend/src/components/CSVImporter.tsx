"use client";
import { useState, useCallback } from "react";
import api from "@/lib/api";
import { Upload, FileText } from "lucide-react";

interface Props {
  classroomId: number;
  onImportComplete: () => void;
}

export default function CSVImporter({ classroomId, onImportComplete }: Props) {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<{ columns: string[]; rows: Record<string, string>[]; total_rows: number; format: string } | null>(null);
  const [assessmentName, setAssessmentName] = useState("Import");
  const [assessmentType, setAssessmentType] = useState("assignment");
  const [importing, setImporting] = useState(false);
  const [result, setResult] = useState<{ rows_imported: number; warnings: string[]; errors: string[] } | null>(null);

  const handleFileChange = useCallback(async (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (!f) return;
    setFile(f);
    setResult(null);

    const formData = new FormData();
    formData.append("file", f);
    try {
      const res = await api.post("/grades/preview", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setPreview(res.data);
    } catch {
      setPreview(null);
    }
  }, []);

  const handleImport = async () => {
    if (!file) return;
    setImporting(true);
    const formData = new FormData();
    formData.append("file", file);
    formData.append("classroom_id", classroomId.toString());
    formData.append("assessment_name", assessmentName);
    formData.append("assessment_type", assessmentType);
    try {
      const res = await api.post("/grades/import", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setResult(res.data);
      onImportComplete();
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Import failed";
      setResult({ rows_imported: 0, warnings: [], errors: [msg] });
    } finally {
      setImporting(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:border-blue-400 transition">
        <Upload className="w-10 h-10 text-gray-400 mx-auto mb-2" />
        <p className="text-sm text-gray-600 mb-2">Upload CSV file with student grades</p>
        <input type="file" accept=".csv" onChange={handleFileChange} className="text-sm" />
      </div>

      {preview && (
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <div className="flex items-center gap-2 mb-3">
            <FileText className="w-4 h-4 text-blue-600" />
            <span className="text-sm font-medium">Preview — {preview.total_rows} rows, format: {preview.format}</span>
          </div>
          <div className="overflow-x-auto max-h-64">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b">
                  {preview.columns.map((c) => (
                    <th key={c} className="text-left py-1 px-2 font-medium text-gray-600">{c}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {preview.rows.map((row, i) => (
                  <tr key={i} className="border-b border-gray-100">
                    {preview.columns.map((c) => (
                      <td key={c} className="py-1 px-2">{String(row[c] ?? "")}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="grid grid-cols-2 gap-4 mt-4">
            <div>
              <label className="text-xs font-medium text-gray-600">Assessment Name</label>
              <input
                value={assessmentName}
                onChange={(e) => setAssessmentName(e.target.value)}
                className="w-full mt-1 px-3 py-2 border border-gray-300 rounded-lg text-sm"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-gray-600">Type</label>
              <select
                value={assessmentType}
                onChange={(e) => setAssessmentType(e.target.value)}
                className="w-full mt-1 px-3 py-2 border border-gray-300 rounded-lg text-sm"
              >
                <option value="assignment">Assignment</option>
                <option value="quiz">Quiz</option>
                <option value="midterm">Midterm</option>
                <option value="final">Final</option>
                <option value="project">Project</option>
              </select>
            </div>
          </div>
          <button
            onClick={handleImport}
            disabled={importing}
            className="mt-4 w-full px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-700 disabled:opacity-50"
          >
            {importing ? "Importing..." : `Import ${preview.total_rows} rows`}
          </button>
        </div>
      )}

      {result && (
        <div className={`rounded-lg p-4 ${result.errors.length ? "bg-red-50 border border-red-200" : "bg-green-50 border border-green-200"}`}>
          <p className="text-sm font-medium">{result.rows_imported} rows imported successfully</p>
          {result.warnings.map((w, i) => (
            <p key={i} className="text-xs text-yellow-700 mt-1">⚠ {w}</p>
          ))}
          {result.errors.map((e, i) => (
            <p key={i} className="text-xs text-red-700 mt-1">✗ {e}</p>
          ))}
        </div>
      )}
    </div>
  );
}
