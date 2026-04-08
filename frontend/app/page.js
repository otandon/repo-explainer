"use client";
import { useState } from "react";

export default function Home() {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState("summary");

  async function handleSubmit() {
    if (!url.startsWith("https://github.com/")) {
      setError("Please enter a valid GitHub URL");
      return;
    }
    setLoading(true);
    setResult(null);
    setError(null);
    try {
      const res = await fetch("https://repo-explainer-backend.onrender.com/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url }),
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Analysis failed");
      }
      const data = await res.json();
      setResult(data);
      setActiveTab("summary");
    } catch (e) {
      setError(e.message || "Something went wrong. Is the backend running?");
    } finally {
      setLoading(false);
    }
  }

  const tabs = ["summary", "onboarding", "code_review"];
  const tabLabels = { summary: "Summary", onboarding: "Onboarding", code_review: "Code Review" };

  return (
    <main className="min-h-screen bg-gray-950 text-gray-100 p-8">
      <div className="max-w-3xl mx-auto">
      <div className="mb-10">
        <h1 className="text-3xl font-bold mb-2">Repo Explainer</h1>
        {result ? (
          <p className="text-blue-400 font-medium">
            Showing results for{" "}
            <span className="font-mono">{result.repo_name}</span>
          </p>
        ) : (
          <p className="text-gray-400">Paste a GitHub URL and get an instant plain-English breakdown.</p>
        )}
      </div>
        <div className="flex gap-3 mb-8">
          <input
            type="text"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSubmit()}
            placeholder="https://github.com/owner/repo"
            className="flex-1 bg-gray-900 border border-gray-700 rounded-lg px-4 py-3 text-sm focus:outline-none focus:border-blue-500"
          />
          <button
            onClick={handleSubmit}
            disabled={loading}
            className="bg-blue-600 hover:bg-blue-500 disabled:opacity-50 disabled:cursor-not-allowed px-6 py-3 rounded-lg text-sm font-medium transition-colors"
          >
            {loading ? "Analyzing..." : "Analyze"}
          </button>
        </div>
        {error && (
          <div className="bg-red-900 border border-red-700 text-red-300 rounded-lg px-4 py-3 text-sm mb-6">
            {error}
          </div>
        )}
        {loading && (
          <div className="space-y-4 animate-pulse">
            <div className="flex gap-2 mb-6">
              <div className="h-9 w-24 bg-gray-800 rounded-md"></div>
              <div className="h-9 w-24 bg-gray-800 rounded-md"></div>
              <div className="h-9 w-24 bg-gray-800 rounded-md"></div>
            </div>
            <div className="bg-gray-900 border border-gray-800 rounded-lg p-6 space-y-3">
              <div className="h-3 bg-gray-800 rounded w-full"></div>
              <div className="h-3 bg-gray-800 rounded w-5/6"></div>
              <div className="h-3 bg-gray-800 rounded w-4/6"></div>
              <div className="h-3 bg-gray-800 rounded w-full mt-4"></div>
              <div className="h-3 bg-gray-800 rounded w-3/4"></div>
            </div>
          </div>
        )}
        {result && (
          <div>
            <div className="flex gap-1 mb-6 bg-gray-900 p-1 rounded-lg w-fit">
              {tabs.map((tab) => (
                <button
                  key={tab}
                  onClick={() => setActiveTab(tab)}
                  className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${activeTab === tab ? "bg-blue-600 text-white" : "text-gray-400 hover:text-gray-200"}`}
                >
                  {tabLabels[tab]}
                </button>
              ))}
            </div>
            <div className="bg-gray-900 border border-gray-800 rounded-lg p-6">
              <p className="text-gray-200 text-sm leading-relaxed whitespace-pre-wrap">
                {result[activeTab]}
              </p>
              <button
                onClick={() => navigator.clipboard.writeText(result[activeTab])}
                className="mt-4 text-xs text-gray-500 hover:text-gray-300 transition-colors"
              >
                Copy to clipboard
              </button>
            </div>
          </div>
        )}
      </div>
    </main>
  );
}