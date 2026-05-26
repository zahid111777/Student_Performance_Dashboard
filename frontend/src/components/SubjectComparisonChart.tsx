"use client";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

interface Props {
  data: { subject: string; mean: number; pass_rate: number }[];
}

export default function SubjectComparisonChart({ data }: Props) {
  if (!data?.length) return <p className="text-gray-500 text-sm">No subject data available</p>;

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6">
      <h3 className="text-sm font-semibold text-gray-900 mb-4">Subject Comparison</h3>
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={data} layout="vertical">
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis type="number" domain={[0, 100]} />
          <YAxis dataKey="subject" type="category" tick={{ fontSize: 11 }} width={100} />
          <Tooltip />
          <Bar dataKey="mean" fill="#2563EB" radius={[0, 4, 4, 0]} name="Average %" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
