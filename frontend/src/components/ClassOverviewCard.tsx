import Link from "next/link";

interface Props {
  classroom: {
    id: number;
    name: string;
    academic_year?: string;
    grade_level?: string;
    student_count: number;
  };
  analytics?: {
    class_average: number;
    pass_rate: number;
  };
  atRiskCount?: number;
}

export default function ClassOverviewCard({ classroom, analytics, atRiskCount }: Props) {
  return (
    <Link
      href={`/dashboard/class/${classroom.id}`}
      className="block bg-white rounded-lg border border-gray-200 p-6 hover:shadow-md transition"
    >
      <h3 className="text-lg font-semibold text-gray-900 mb-1">{classroom.name}</h3>
      <p className="text-sm text-gray-500 mb-4">
        {classroom.grade_level && `${classroom.grade_level} · `}
        {classroom.academic_year || ""}
      </p>
      <div className="grid grid-cols-2 gap-4">
        <div>
          <p className="text-2xl font-bold text-gray-900">{classroom.student_count}</p>
          <p className="text-xs text-gray-500">Students</p>
        </div>
        {analytics && (
          <>
            <div>
              <p className="text-2xl font-bold text-blue-600">{analytics.class_average}%</p>
              <p className="text-xs text-gray-500">Average</p>
            </div>
            <div>
              <p className="text-2xl font-bold text-green-600">{analytics.pass_rate}%</p>
              <p className="text-xs text-gray-500">Pass Rate</p>
            </div>
            <div>
              <p className="text-2xl font-bold text-red-600">{atRiskCount ?? 0}</p>
              <p className="text-xs text-gray-500">At Risk</p>
            </div>
          </>
        )}
      </div>
    </Link>
  );
}
