import PerformanceTierBadge from "./PerformanceTierBadge";

interface Props {
  student: {
    student_name: string;
    overall_average: number;
    rank: number;
    total_students: number;
    percentile: number;
    tier: string;
  };
}

export default function StudentProfileCard({ student }: Props) {
  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold text-gray-900">{student.student_name}</h2>
        <PerformanceTierBadge tier={student.tier} />
      </div>
      <div className="grid grid-cols-3 gap-4">
        <div>
          <p className="text-3xl font-bold text-blue-600">{student.overall_average}%</p>
          <p className="text-xs text-gray-500">Overall Average</p>
        </div>
        <div>
          <p className="text-3xl font-bold text-gray-900">#{student.rank}</p>
          <p className="text-xs text-gray-500">Rank of {student.total_students}</p>
        </div>
        <div>
          <p className="text-3xl font-bold text-green-600">{student.percentile}%</p>
          <p className="text-xs text-gray-500">Percentile</p>
        </div>
      </div>
    </div>
  );
}
