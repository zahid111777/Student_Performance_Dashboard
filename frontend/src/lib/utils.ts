export function cn(...classes: (string | undefined | false)[]) {
  return classes.filter(Boolean).join(" ");
}

export function formatDate(date: string | Date) {
  return new Date(date).toLocaleDateString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

export function tierColor(tier: string) {
  switch (tier) {
    case "Excellent": return "bg-green-100 text-green-800";
    case "Good": return "bg-blue-100 text-blue-800";
    case "Average": return "bg-yellow-100 text-yellow-800";
    case "Needs Support": return "bg-red-100 text-red-800";
    default: return "bg-gray-100 text-gray-800";
  }
}

export function riskColor(level: string) {
  switch (level) {
    case "Critical": return "bg-red-600 text-white";
    case "High": return "bg-red-100 text-red-800";
    case "Moderate": return "bg-yellow-100 text-yellow-800";
    default: return "bg-gray-100 text-gray-800";
  }
}
