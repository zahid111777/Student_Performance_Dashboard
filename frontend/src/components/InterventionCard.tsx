export default function InterventionCard({ content, provider }: { content: string; provider?: string }) {
  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-sm font-semibold text-gray-900">AI Intervention Suggestions</h3>
        {provider && <span className="text-xs text-gray-400">via {provider}</span>}
      </div>
      <div className="prose prose-sm max-w-none text-gray-700 whitespace-pre-wrap">{content}</div>
    </div>
  );
}
