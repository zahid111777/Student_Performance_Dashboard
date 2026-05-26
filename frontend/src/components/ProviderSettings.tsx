"use client";
import { useState } from "react";
import api from "@/lib/api";

export default function ProviderSettings() {
  const [settings, setSettings] = useState({
    preferred_provider: "groq",
    groq_api_key: "",
    openrouter_api_key: "",
    openai_api_key: "",
    gemini_api_key: "",
  });
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  const [testing, setTesting] = useState<string | null>(null);
  const [testResult, setTestResult] = useState("");

  const handleSave = async () => {
    setSaving(true);
    try {
      const data: Record<string, string> = { preferred_provider: settings.preferred_provider };
      if (settings.groq_api_key) data.groq_api_key = settings.groq_api_key;
      if (settings.openrouter_api_key) data.openrouter_api_key = settings.openrouter_api_key;
      if (settings.openai_api_key) data.openai_api_key = settings.openai_api_key;
      if (settings.gemini_api_key) data.gemini_api_key = settings.gemini_api_key;
      await api.put("/settings/providers", data);
      setMessage("Settings saved!");
    } catch {
      setMessage("Failed to save settings");
    } finally {
      setSaving(false);
    }
  };

  const handleTest = async (provider: string) => {
    setTesting(provider);
    setTestResult("");
    try {
      const res = await api.post(`/settings/providers/test?provider=${provider}`);
      setTestResult(res.data.success ? `${provider}: OK` : `${provider}: ${res.data.error}`);
    } catch {
      setTestResult(`${provider}: Failed`);
    } finally {
      setTesting(null);
    }
  };

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6 space-y-4">
      <h3 className="text-sm font-semibold text-gray-900">Provider Settings</h3>
      <div>
        <label className="text-xs font-medium text-gray-600">Preferred Provider</label>
        <select
          value={settings.preferred_provider}
          onChange={(e) => setSettings({ ...settings, preferred_provider: e.target.value })}
          className="w-full mt-1 px-3 py-2 border border-gray-300 rounded-lg text-sm"
        >
          <option value="groq">Groq</option>
          <option value="openrouter">OpenRouter</option>
          <option value="openai">OpenAI</option>
          <option value="gemini">Gemini</option>
        </select>
      </div>
      {["groq", "openrouter", "openai", "gemini"].map((p) => (
        <div key={p}>
          <label className="text-xs font-medium text-gray-600 capitalize">{p} API Key</label>
          <div className="flex gap-2 mt-1">
            <input
              type="password"
              placeholder={`Enter ${p} API key`}
              value={(settings as Record<string, string>)[`${p}_api_key`] || ""}
              onChange={(e) => setSettings({ ...settings, [`${p}_api_key`]: e.target.value })}
              className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm"
            />
            <button
              onClick={() => handleTest(p)}
              disabled={testing === p}
              className="px-3 py-2 border border-gray-300 rounded-lg text-sm hover:bg-gray-50"
            >
              {testing === p ? "..." : "Test"}
            </button>
          </div>
        </div>
      ))}
      {testResult && <p className="text-sm text-gray-600">{testResult}</p>}
      <button
        onClick={handleSave}
        disabled={saving}
        className="w-full px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-700 disabled:opacity-50"
      >
        {saving ? "Saving..." : "Save Settings"}
      </button>
      {message && <p className="text-sm text-center text-gray-600">{message}</p>}
    </div>
  );
}
