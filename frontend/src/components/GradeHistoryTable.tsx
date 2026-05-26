import { formatDate } from "@/lib/utils";

interface Grade {
  assessment: string;
  percentage: number;
  date?: string;
}

export default function GradeHistoryTable({ grades }: { grades: Grade[] }) {
  if (!grades?.length) return <p className="text-gray-500 text-sm">No grade history</p>;

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6">
      <h3 className="text-sm font-semibold text-gray-900 mb-4">Grade History</h3>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-gray-200">
              <th className="text-left py-2 px-3 font-medium text-gray-600">Assessment</th>
              <th className="text-left py-2 px-3 font-medium text-gray-600">Percentage</th>
              <th className="text-left py-2 px-3 font-medium text-gray-600">Date</th>
            </tr>
          </thead>
          <tbody>
            {grades.map((g, i) => (
              <tr key={i} className="border-b border-gray-100">
                <td className="py-2 px-3">{g.assessment}</td>
                <td className="py-2 px-3 font-medium">{g.percentage}%</td>
                <td className="py-2 px-3 text-gray-500">{g.date ? formatDate(g.date) : "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
