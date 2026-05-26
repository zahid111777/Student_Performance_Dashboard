"use client";
import { useEffect, useState } from "react";
import api from "@/lib/api";
import { CheckCircle, XCircle } from "lucide-react";

export default function ProviderStatus() {
  const [status, setStatus] = useState<Record<string, boolean>>({});

  useEffect(() => {
    api.get("/settings/providers").then((res) => setStatus(res.data)).catch(() => {});
  }, []);

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6">
      <h3 className="text-sm font-semibold text-gray-900 mb-4">LLM Provider Status</h3>
      <div className="space-y-2">
        {Object.entries(status).map(([provider, configured]) => (
          <div key={provider} className="flex items-center justify-between py-1">
            <span className="text-sm capitalize">{provider}</span>
            {configured ? (
              <CheckCircle className="w-4 h-4 text-green-500" />
            ) : (
              <XCircle className="w-4 h-4 text-gray-300" />
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
