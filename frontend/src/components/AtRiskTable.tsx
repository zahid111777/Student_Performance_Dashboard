"use client";
import Link from "next/link";
import { riskColor } from "@/lib/utils";

interface AtRiskStudent {
  student_id: number;
  student_name: string;
  risk_level: string;
  criteria_triggered: string[];
  current_average: number;
  class_average: number;
  weakest_subject: string;
  trend_direction: string;
}

export default function AtRiskTable({ students }: { students: AtRiskStudent[] }) {
  if (!students?.length) {
    return (
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <h3 className="text-sm font-semibold text-gray-900 mb-2">At-Risk Students</h3>
        <p className="text-gray-500 text-sm">No at-risk students identified</p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6">
      <h3 className="text-sm font-semibold text-gray-900 mb-4">At-Risk Students ({students.length})</h3>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-gray-200">
              <th className="text-left py-2 px-3 font-medium text-gray-600">Student</th>
              <th className="text-left py-2 px-3 font-medium text-gray-600">Risk Level</th>
              <th className="text-left py-2 px-3 font-medium text-gray-600">Average</th>
              <th className="text-left py-2 px-3 font-medium text-gray-600">Weakest Subject</th>
              <th className="text-left py-2 px-3 font-medium text-gray-600">Issues</th>
              <th className="text-left py-2 px-3 font-medium text-gray-600">Actions</th>
            </tr>
          </thead>
          <tbody>
            {students.map((s) => (
              <tr key={s.student_id} className="border-b border-gray-100 hover:bg-gray-50">
                <td className="py-2 px-3 font-medium">{s.student_name}</td>
                <td className="py-2 px-3">
                  <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${riskColor(s.risk_level)}`}>
                    {s.risk_level}
                  </span>
                </td>
                <td className="py-2 px-3">{s.current_average}%</td>
                <td className="py-2 px-3">{s.weakest_subject}</td>
                <td className="py-2 px-3 text-xs text-gray-500">{s.criteria_triggered.join(", ")}</td>
                <td className="py-2 px-3">
                  <Link
                    href={`/dashboard/student/${s.student_id}`}
                    className="text-blue-600 hover:underline text-xs"
                  >
                    View Profile
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
