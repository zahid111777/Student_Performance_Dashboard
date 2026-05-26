import { tierColor } from "@/lib/utils";

export default function PerformanceTierBadge({ tier }: { tier: string }) {
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${tierColor(tier)}`}>
      {tier}
    </span>
  );
}
