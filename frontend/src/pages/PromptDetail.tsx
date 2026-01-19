import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, Play, CheckCircle, Database, Cpu, FileText, ArrowRight, TrendingUp } from 'lucide-react';
import { LineChart, Line, Tooltip, ResponsiveContainer, CartesianGrid, XAxis, YAxis, Area } from 'recharts';

interface PromptVersion {
    prompt_id: string;
    version: number;
    template: string;
    output_schema: Record<string, string>;
    status: 'draft' | 'testing' | 'production' | 'deprecated';
    created_at: string;
    rationale?: string;
    parent_version?: number;
}

export default function PromptDetail() {
    const { id } = useParams();
    const [versions, setVersions] = useState<number[]>([]);
    const [selectedVersion, setSelectedVersion] = useState<number | null>(null);
    const [promptData, setPromptData] = useState<PromptVersion | null>(null);
    const [loading, setLoading] = useState(true);
    const [currentStep, setCurrentStep] = useState(1);
    const [history, setHistory] = useState<any[]>([]);

    const fetchHistory = React.useCallback(() => {
        if (!id) return;
        console.log(`[API] Fetching history for ${id}...`);
        fetch(`/api/prompts/${id}/history`)
            .then(res => res.json())
            .then(d => {
                console.log(`[API] History loaded for ${id}:`, d.history?.length || 0, 'items');
                setHistory(d.history || []);
            })
            .catch(err => console.error(`[API] History fetch failed:`, err));
    }, [id]);

    useEffect(() => {
        fetchHistory();
        // Removed polling interval to prevent "continuous calling" confusion.
        // User can refresh manually or it updates on evaluation completion.
    }, [fetchHistory]);

    // Load versions
    useEffect(() => {
        if (!id) return;
        fetch(`/api/prompts/${id}/versions`)
            .then(res => res.json())
            .then(data => {
                if (data.versions && data.versions.length > 0) {
                    const sorted = data.versions.map((v: any) => v.version).sort((a: number, b: number) => b - a);
                    setVersions(sorted);
                    setSelectedVersion(prev => prev || sorted[0]);
                }
            })
            .catch(console.error);
    }, [id]);

    // Load specific version details
    useEffect(() => {
        if (!id || !selectedVersion) return;
        setLoading(true);
        fetch(`/api/prompts/${id}/versions/${selectedVersion}`)
            .then(res => res.json())
            .then(data => {
                setPromptData(data);
                setLoading(false);
            })
            .catch(console.error);
    }, [id, selectedVersion]);

    const handlePromote = async () => {
        if (!promptData) return;
        try {
            const res = await fetch(`/api/prompts/${promptData.prompt_id}/versions/${promptData.version}/status`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ status: 'production' })
            });
            if (res.ok) {
                const updated = await res.json();
                setPromptData(updated.version);
            }
        } catch (e) {
            console.error(e);
        }
    };

    const [baselineResults, setBaselineResults] = useState<any>(null);

    if (loading && !promptData) return (
        <div className="h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-purple-50">
            <div className="text-center space-y-4">
                <div className="w-16 h-16 mx-auto border-4 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
                <p className="text-gray-600 font-medium">Loading...</p>
            </div>
        </div>
    );

    const steps = [
        { id: 1, label: 'Template', icon: <FileText size={20} />, color: 'from-blue-500 to-cyan-500' },
        { id: 2, label: 'Synthetic Test', icon: <Database size={20} />, color: 'from-purple-500 to-pink-500' },
        { id: 3, label: 'Evaluate', icon: <Play size={20} />, color: 'from-amber-500 to-orange-500' },
        { id: 4, label: 'UI Improved Accuracy', icon: <TrendingUp size={20} />, color: 'from-emerald-500 to-teal-500' }
    ];

    return (
        <div className="min-h-screen bg-gradient-to-br from-blue-50 via-purple-50 to-pink-50">
            {/* Header with Gradient */}
            <header className="sticky top-0 z-50 glass border-b border-white/20 shadow-lg">
                <div className="max-w-7xl mx-auto px-6 py-4">
                    <div className="flex items-center justify-between mb-6">
                        <div className="flex items-center gap-4">
                            <Link
                                to="/"
                                className="p-2 hover:bg-white/50 rounded-xl transition-all duration-300 hover:scale-110"
                            >
                                <ArrowLeft size={20} className="text-gray-700" />
                            </Link>
                            <div className="h-8 w-px bg-gradient-to-b from-transparent via-gray-300 to-transparent"></div>
                            <div>
                                <h1 className="text-xl font-bold text-gradient">{id}</h1>
                                <p className="text-xs text-gray-500 font-medium">Version {selectedVersion}</p>
                            </div>
                        </div>

                        <select
                            value={selectedVersion || ''}
                            onChange={(e) => setSelectedVersion(Number(e.target.value))}
                            className="px-4 py-2 bg-white border-2 border-gray-200 rounded-xl text-sm font-medium text-gray-700 hover:border-blue-300 focus:border-blue-500 focus:ring-2 focus:ring-blue-200 outline-none transition-all cursor-pointer shadow-sm"
                        >
                            {versions.map(v => (
                                <option key={v} value={v}>Version {v}</option>
                            ))}
                        </select>
                    </div>

                    {/* Step Flow with Circles and Arrows */}
                    <div className="relative py-8">
                        <div className="flex items-center justify-between max-w-5xl mx-auto px-4">
                            {steps.map((step, index) => (
                                <React.Fragment key={step.id}>
                                    {/* Step Circle */}
                                    <div className={`flex flex-col items-center relative z-10 transition-all duration-500 ${currentStep < step.id ? 'opacity-50' : ''
                                        }`}>
                                        <button
                                            onClick={() => setCurrentStep(step.id)}
                                            className="relative transition-all duration-500 focus:outline-none focus:ring-4 focus:ring-blue-200 rounded-full"
                                            disabled={currentStep < step.id}
                                        >
                                            {/* Circle */}
                                            <div className={`w-20 h-20 rounded-full flex items-center justify-center transition-all duration-500 ${currentStep === step.id
                                                ? `bg-gradient-to-br ${step.color} shadow-2xl ring-4 ring-white scale-110`
                                                : currentStep > step.id
                                                    ? 'bg-emerald-100 border-4 border-emerald-300 shadow-lg'
                                                    : 'bg-gray-200 border-4 border-gray-300 shadow-sm'
                                                }`}>
                                                {currentStep > step.id ? (
                                                    <CheckCircle size={32} className="text-emerald-600" />
                                                ) : (
                                                    <div className={`transition-colors duration-500 ${currentStep === step.id ? 'text-white' : 'text-gray-500'}`}>
                                                        {step.icon}
                                                    </div>
                                                )}
                                            </div>
                                            {/* Step Label */}
                                            <div className={`mt-3 text-center transition-all duration-500 ${currentStep === step.id
                                                ? 'text-gray-900 font-bold'
                                                : currentStep < step.id
                                                    ? 'text-gray-400 font-medium'
                                                    : 'text-gray-600 font-semibold'
                                                }`}>
                                                <div className="text-sm whitespace-nowrap">{step.label}</div>
                                            </div>
                                        </button>
                                    </div>

                                    {/* Arrow between steps */}
                                    {index < steps.length - 1 && (
                                        <div className={`flex-1 mx-2 transition-all duration-500 ${currentStep < step.id ? 'opacity-30' : ''
                                            }`}>
                                            <div className="relative h-1 bg-gray-200 rounded-full overflow-hidden">
                                                <div
                                                    className={`absolute top-0 left-0 h-full bg-gradient-to-r ${step.color} transition-all duration-500 ${currentStep > step.id ? 'w-full' : currentStep === step.id ? 'w-1/2' : 'w-0'
                                                        }`}
                                                ></div>
                                            </div>
                                            <div className="flex justify-end mt-1">
                                                <ArrowRight
                                                    size={20}
                                                    className={`transition-all duration-500 ${currentStep > step.id
                                                        ? 'text-emerald-600'
                                                        : currentStep === step.id
                                                            ? 'text-gray-500'
                                                            : 'text-gray-300'
                                                        }`}
                                                />
                                            </div>
                                        </div>
                                    )}
                                </React.Fragment>
                            ))}
                        </div>
                    </div>
                </div>
            </header>

            {/* Content Area */}
            <main className="max-w-7xl mx-auto px-6 py-12">
                <div className="animate-fade-in">
                    {currentStep === 1 && promptData && (
                        <div className="space-y-8">
                            <div className="card-gradient rounded-3xl p-8">
                                <div className="flex items-center justify-between mb-6">
                                    <div>
                                        <h2 className="text-2xl font-bold text-gray-900 mb-2">Template</h2>
                                        <p className="text-gray-600">Create and manage your prompt template.</p>
                                    </div>
                                </div>

                                <div className="bg-gradient-to-br from-gray-50 to-blue-50 rounded-2xl border-2 border-gray-200 p-8">
                                    <div className="space-y-4">
                                        <label className="text-xs font-bold text-gray-600 uppercase tracking-wider">Prompt Template</label>
                                        <textarea
                                            className="w-full bg-white border-2 border-gray-200 text-gray-900 p-6 rounded-xl focus:border-blue-500 focus:ring-2 focus:ring-blue-200 outline-none transition-all min-h-[300px] text-sm font-mono"
                                            value={promptData.template}
                                            readOnly
                                        />
                                        <div className="mt-4">
                                            <label className="text-xs font-bold text-gray-600 uppercase tracking-wider block mb-2">Output Schema</label>
                                            <pre className="bg-white border-2 border-gray-200 p-4 rounded-xl text-sm text-gray-700 overflow-auto">
                                                {JSON.stringify(promptData.output_schema, null, 2)}
                                            </pre>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    )}

                    {currentStep === 2 && promptData && (
                        <div className="space-y-8">
                            <div className="card-gradient rounded-3xl p-8">
                                <div className="flex items-center justify-between mb-6">
                                    <div>
                                        <h2 className="text-2xl font-bold text-gray-900 mb-2">Synthetic Tests & Playground</h2>
                                        <p className="text-gray-600">Prepare your evaluation dataset and manually verify logic.</p>
                                    </div>
                                    <button className="btn-outline px-6 py-3 rounded-xl text-sm font-bold">
                                        Import Dataset
                                    </button>
                                </div>

                                <div className="grid grid-cols-12 gap-8">
                                    <div className="col-span-4">
                                        <PromptOptimizerConfig prompt={promptData} />
                                    </div>
                                    <div className="col-span-8 border-l-2 border-gray-100 pl-8">
                                        <PromptPlayground prompt={promptData} />
                                    </div>
                                </div>
                            </div>
                        </div>
                    )}

                    {currentStep === 3 && promptData && (
                        <div className="space-y-8">
                            <div className="card-gradient rounded-3xl p-8">
                                <div className="mb-8">
                                    <h2 className="text-2xl font-bold text-gray-900 mb-2">Baseline Evaluation</h2>
                                    <p className="text-gray-600 mb-6">Run high-volume tests to measure version accuracy.</p>

                                    {/* Analytics Graph */}
                                    <div className="bg-gradient-to-br from-blue-50 to-purple-50 rounded-2xl border-2 border-blue-200 p-6 mb-6">
                                        <h3 className="text-sm font-bold text-gray-700 mb-4 uppercase tracking-wider">Accuracy Trend</h3>
                                        <div className="h-64">
                                            <PromptAnalyticsGraph history={history} />
                                        </div>
                                    </div>
                                </div>

                                <PromptEvaluation
                                    prompt={promptData}
                                    history={history}
                                    onFetchHistory={fetchHistory}
                                    onResultsUpdate={(res) => {
                                        setBaselineResults(res);
                                        fetchHistory();
                                    }}
                                />
                            </div>
                        </div>
                    )}

                    {currentStep === 4 && promptData && (
                        <div className="space-y-8">
                            <div className="card-gradient rounded-3xl p-8">
                                <div className="flex items-center justify-between mb-8">
                                    <div>
                                        <h2 className="text-2xl font-bold text-gray-900 mb-2">Optimization Results</h2>
                                        <p className="text-gray-600">Review final metrics and auto-improve your prompt.</p>
                                    </div>
                                    {baselineResults?.test_cases?.some((r: any) => !r.passed) && (
                                        <button
                                            onClick={async () => {
                                                const btn = document.getElementById('opt-btn');
                                                if (btn) btn.innerText = 'OPTIMIZING...';
                                                try {
                                                    const failed = baselineResults.test_cases.filter((r: any) => !r.passed).map((r: any) => ({
                                                        input: r.input,
                                                        expected: r.expected,
                                                        actual: r.actual
                                                    }));
                                                    const res = await fetch('/api/optimize/run', {
                                                        method: 'POST',
                                                        headers: { 'Content-Type': 'application/json' },
                                                        body: JSON.stringify({
                                                            prompt_id: promptData.prompt_id,
                                                            version: promptData.version,
                                                            failed_cases: failed
                                                        })
                                                    });
                                                    const data = await res.json();
                                                    if (data.success) {
                                                        window.location.reload(); // Reload to see the new version
                                                    } else {
                                                        alert('Optimization failed: ' + (data.error || 'Unknown error'));
                                                    }
                                                } catch (err) {
                                                    console.error(err);
                                                    alert('Optimization failed. See console.');
                                                } finally {
                                                    if (btn) btn.innerText = 'AUTO-IMPROVE PROMPT';
                                                }
                                            }}
                                            id="opt-btn"
                                            className="btn-premium px-10 py-4 rounded-2xl text-sm font-bold shadow-xl flex items-center gap-3"
                                        >
                                            <Cpu size={20} />
                                            AUTO-IMPROVE PROMPT
                                        </button>
                                    )}
                                </div>

                                <div className="space-y-6">
                                    {baselineResults ? (
                                        <div className="bg-gradient-to-br from-emerald-50 to-teal-50 border-2 border-emerald-200 rounded-3xl p-8">
                                            <div className="text-center space-y-4">
                                                <div className="text-6xl font-black text-emerald-600">
                                                    {(baselineResults.metrics?.accuracy * 100).toFixed(1)}<span className="text-2xl opacity-40 ml-2">%</span>
                                                </div>
                                                <div className="text-sm font-bold text-gray-600 uppercase tracking-wider">Final Accuracy Score</div>
                                                <div className="flex items-center justify-center gap-4 mt-6">
                                                    <div className="px-6 py-3 bg-white rounded-xl border-2 border-emerald-200">
                                                        <div className="text-xs text-gray-500 font-bold uppercase">Total Tests</div>
                                                        <div className="text-2xl font-black text-gray-900">{baselineResults.test_cases?.length || 0}</div>
                                                    </div>
                                                    <div className="px-6 py-3 bg-white rounded-xl border-2 border-emerald-200">
                                                        <div className="text-xs text-gray-500 font-bold uppercase">Passed</div>
                                                        <div className="text-2xl font-black text-emerald-600">
                                                            {baselineResults.test_cases?.filter((r: any) => r.passed).length || 0}
                                                        </div>
                                                    </div>
                                                    <div className="px-6 py-3 bg-white rounded-xl border-2 border-emerald-200">
                                                        <div className="text-xs text-gray-500 font-bold uppercase">Failed</div>
                                                        <div className="text-2xl font-black text-red-600">
                                                            {baselineResults.test_cases?.filter((r: any) => !r.passed).length || 0}
                                                        </div>
                                                    </div>
                                                </div>
                                            </div>
                                        </div>
                                    ) : (
                                        <div className="bg-gradient-to-br from-gray-50 to-blue-50 rounded-2xl border-2 border-gray-200 p-12 text-center">
                                            <TrendingUp size={48} className="mx-auto text-gray-400 mb-4" />
                                            <p className="text-gray-600 font-medium">Run evaluation first to see accuracy improvements</p>
                                        </div>
                                    )}
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            </main>

            {/* Floating Action Footer */}
            <footer className="fixed bottom-0 left-0 right-0 z-40">
                <div className="max-w-7xl mx-auto px-6 py-4">
                    <div className="glass rounded-2xl px-8 py-4 flex items-center justify-between shadow-2xl border border-white/20">
                        <button
                            disabled={currentStep === 1}
                            onClick={() => setCurrentStep(prev => prev - 1)}
                            className="flex items-center gap-2 px-6 py-3 rounded-xl font-bold text-sm text-gray-600 hover:text-gray-900 hover:bg-white/50 disabled:opacity-0 transition-all"
                        >
                            <ArrowLeft size={18} /> Back
                        </button>

                        <div className="flex items-center gap-4">
                            <button
                                onClick={handlePromote}
                                className="btn-secondary px-8 py-3 rounded-xl text-sm font-bold"
                            >
                                Save Draft
                            </button>
                            {currentStep < 4 ? (
                                <button
                                    onClick={() => setCurrentStep(prev => prev + 1)}
                                    className="btn-premium px-10 py-3 rounded-xl text-sm font-bold flex items-center gap-3"
                                >
                                    Proceed to {steps.find(s => s.id === currentStep + 1)?.label}
                                    <ArrowLeft size={18} className="rotate-180" />
                                </button>
                            ) : (
                                <button
                                    onClick={() => window.location.href = '/'}
                                    className="btn-premium px-10 py-3 rounded-xl text-sm font-bold flex items-center gap-2"
                                >
                                    <CheckCircle size={18} /> Complete Workflow
                                </button>
                            )}
                        </div>
                    </div>
                </div>
            </footer>
        </div>
    );
}

// Sub-components refactored for the new flow structure
function PromptOptimizerConfig({ prompt }: { prompt: PromptVersion }) {
    const [testCases, setTestCases] = useState<any[]>([]);
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        fetch(`/api/datasets/${prompt.prompt_id}`)
            .then(r => r.json())
            .then(d => setTestCases(d.cases || []))
            .catch(console.error);
    }, [prompt.prompt_id]);

    const handleGenerate = async () => {
        setLoading(true);
        try {
            const res = await fetch(`/api/datasets/${prompt.prompt_id}/generate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ count: 3 })
            });
            const data = await res.json();
            if (data.cases) setTestCases(prev => [...prev, ...data.cases]);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <h4 className="text-xs font-bold text-gray-600 uppercase tracking-wider">Synthetic Dataset</h4>
                <button
                    onClick={handleGenerate}
                    disabled={loading}
                    className="btn-premium px-4 py-2 rounded-lg text-xs font-bold"
                >
                    {loading ? 'GENERATING...' : 'Generate Cases'}
                </button>
            </div>

            <div className="bg-gradient-to-br from-gray-50 to-blue-50 rounded-2xl border-2 border-gray-200 min-h-[400px] h-[500px] overflow-y-auto p-4 custom-scrollbar">
                {testCases.length === 0 ? (
                    <div className="h-full flex flex-col items-center justify-center text-gray-400 space-y-3">
                        <Database size={40} />
                        <span className="text-sm font-medium">Empty Dataset</span>
                    </div>
                ) : (
                    <div className="grid grid-cols-1 gap-3">
                        {testCases.map((tc, i) => (
                            <div key={i} className="p-4 bg-white border-2 border-gray-200 rounded-xl hover:border-blue-300 hover:shadow-md transition-all">
                                <div className="flex items-center gap-2 mb-2">
                                    <span className="text-xs font-bold text-blue-600">Case {i + 1}</span>
                                </div>
                                <p className="text-sm text-gray-700 font-mono line-clamp-3">{tc.input}</p>
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
}

// --- Sub-components for Workflow Steps ---

function PromptAnalyticsGraph({ history }: { history: any[] }) {
    const data = history.map((h: any) => ({
        version: `V${h.version}`,
        accuracy: h.accuracy
    }));

    if (data.length === 0) {
        return (
            <div className="h-full flex flex-col items-center justify-center text-gray-400 space-y-3">
                <TrendingUp size={48} className="opacity-30" />
                <p className="text-sm font-bold">No evaluation history yet</p>
                <p className="text-xs">Run evaluations to see accuracy trends</p>
            </div>
        );
    }

    return (
        <ResponsiveContainer width="100%" height="100%">
            <LineChart
                data={data}
                margin={{ top: 10, right: 30, left: 10, bottom: 10 }}
            >
                {/* Grid */}
                <defs>
                    <linearGradient id="colorAccuracy" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                        <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                    </linearGradient>
                </defs>

                {/* Axes */}
                <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                <XAxis
                    dataKey="version"
                    stroke="#6b7280"
                    style={{ fontSize: '12px', fontWeight: 'bold' }}
                />
                <YAxis
                    stroke="#6b7280"
                    style={{ fontSize: '12px', fontWeight: 'bold' }}
                    domain={[0, 100]}
                    label={{ value: 'Accuracy %', angle: -90, position: 'insideLeft', style: { fontSize: '12px', fontWeight: 'bold', fill: '#6b7280' } }}
                />

                {/* Tooltip */}
                <Tooltip
                    contentStyle={{
                        backgroundColor: 'white',
                        border: '2px solid #3b82f6',
                        borderRadius: '12px',
                        fontSize: '13px',
                        boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                    }}
                    itemStyle={{ color: '#3b82f6', fontWeight: 'bold' }}
                    formatter={(value: any) => [`${value}%`, 'Accuracy']}
                />

                {/* Area under line */}
                <Area
                    type="monotone"
                    dataKey="accuracy"
                    stroke="none"
                    fill="url(#colorAccuracy)"
                />

                {/* Line */}
                <Line
                    type="monotone"
                    dataKey="accuracy"
                    stroke="#3b82f6"
                    strokeWidth={3}
                    dot={{ r: 6, fill: '#3b82f6', strokeWidth: 2, stroke: '#fff' }}
                    activeDot={{ r: 8, fill: '#3b82f6', strokeWidth: 3, stroke: '#fff' }}
                />
            </LineChart>
        </ResponsiveContainer>
    );
}

function PromptPlayground({ prompt }: { prompt: PromptVersion }) {
    const [inputs, setInputs] = useState<Record<string, string>>({});
    const [output, setOutput] = useState<any>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const variables = Array.from(prompt.template.matchAll(/\{\{\s*(\w+)\s*\}\}/g)).map(m => m[1]);
    const uniqueVars = Array.from(new Set(variables));

    const handleRun = async () => {
        // Check if all variables have values
        const missingVars = uniqueVars.filter(v => !inputs[v] || inputs[v].trim() === '');
        if (missingVars.length > 0) {
            setError(`Please fill in all variables. Missing: ${missingVars.join(', ')}`);
            return;
        }

        setLoading(true);
        setError(null);
        setOutput(null);

        try {
            // Use the endpoint pattern that matches other API calls
            const endpoint = `/api/prompts/${prompt.prompt_id}/play`;
            const requestBody = {
                prompt_id: prompt.prompt_id,
                version: prompt.version,
                inputs
            };

            console.log('Making request to:', endpoint);
            console.log('Request body:', requestBody);

            const res = await fetch(endpoint, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(requestBody)
            });

            console.log('Response status:', res.status, res.statusText);

            if (!res.ok) {
                if (res.status === 404) {
                    // If 404, try alternative endpoint
                    const altRes = await fetch('/api/evaluation/play', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            prompt_id: prompt.prompt_id,
                            version: prompt.version,
                            inputs
                        })
                    });

                    if (!altRes.ok) {
                        const errorData = await altRes.json().catch(() => ({ error: `HTTP ${altRes.status}: ${altRes.statusText}` }));
                        throw new Error(
                            errorData.error || `Endpoint not found (404). ` +
                            `Please ensure your backend has a play endpoint at /api/prompts/${prompt.prompt_id}/play or /api/evaluation/play. ` +
                            `Request was: ${JSON.stringify({ prompt_id: prompt.prompt_id, version: prompt.version, inputs })}`
                        );
                    }

                    const altData = await altRes.json();
                    if (altData.output !== undefined) {
                        setOutput(altData.output);
                    } else if (altData.result !== undefined) {
                        setOutput(altData.result);
                    } else {
                        setOutput(altData);
                    }
                    return;
                }

                const errorData = await res.json().catch(() => ({ error: `HTTP ${res.status}: ${res.statusText}` }));
                throw new Error(errorData.error || `HTTP ${res.status}: ${res.statusText}`);
            }

            const data = await res.json();
            console.log('Response data:', data);

            // Handle different possible response structures
            if (data.output !== undefined) {
                setOutput(data.output);
            } else if (data.result !== undefined) {
                setOutput(data.result);
            } else if (data.response !== undefined) {
                setOutput(data.response);
            } else if (data.data !== undefined) {
                setOutput(data.data);
            } else {
                // If no output field, show the whole response
                setOutput(data);
            }
        } catch (err: any) {
            const errorMsg = err.message || 'Failed to run manual test. Please check your inputs and try again.';
            setError(errorMsg);
            console.error('Manual test error:', err);
            console.error('Request details:', {
                prompt_id: prompt.prompt_id,
                version: prompt.version,
                inputs
            });
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="grid grid-cols-2 gap-8 h-full">
            <div className="space-y-4">
                <div className="flex items-center justify-between">
                    <h4 className="text-xs font-bold text-gray-600 uppercase tracking-wider">Active Variables</h4>
                    <span className="text-xs text-blue-600 font-bold bg-blue-100 px-3 py-1 rounded-full">
                        {uniqueVars.length} FOUND
                    </span>
                </div>

                <div className="bg-gradient-to-br from-gray-50 to-blue-50 border-2 border-gray-200 p-6 rounded-2xl space-y-4">
                    {uniqueVars.length === 0 ? (
                        <div className="text-gray-400 text-sm text-center py-8">No variables detected.</div>
                    ) : (
                        <div className="space-y-4">
                            {uniqueVars.map(v => (
                                <div key={v} className="space-y-2">
                                    <label className="text-xs font-bold text-gray-700 uppercase">{v}</label>
                                    <textarea
                                        placeholder={`Value for ${v}...`}
                                        className="w-full bg-white border-2 border-gray-200 text-gray-900 p-4 rounded-xl focus:border-blue-500 focus:ring-2 focus:ring-blue-200 outline-none transition-all h-24 text-sm font-mono"
                                        value={inputs[v] || ''}
                                        onChange={e => setInputs(prev => ({ ...prev, [v]: e.target.value }))}
                                    />
                                </div>
                            ))}
                        </div>
                    )}
                    {error && (
                        <div className="bg-red-50 border-2 border-red-200 rounded-xl p-4">
                            <p className="text-sm text-red-700 font-bold">{error}</p>
                        </div>
                    )}
                    <button
                        onClick={handleRun}
                        disabled={loading || uniqueVars.length === 0}
                        className="btn-premium w-full py-4 rounded-xl text-sm font-bold disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                        {loading ? 'EXECUTING...' : 'Run Manual Test'}
                    </button>
                </div>
            </div>

            <div className="space-y-4 h-full flex flex-col">
                <h4 className="text-xs font-bold text-gray-600 uppercase tracking-wider">Inference Output</h4>
                <div className="bg-gradient-to-br from-gray-900 to-gray-800 flex-1 rounded-2xl shadow-inner p-6 font-mono text-sm overflow-auto custom-scrollbar border-2 border-gray-700">
                    {loading ? (
                        <div className="h-full flex flex-col items-center justify-center text-gray-400 space-y-4">
                            <div className="w-12 h-12 border-4 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
                            <p className="text-xs font-bold text-center">Running test...</p>
                        </div>
                    ) : error ? (
                        <div className="h-full flex flex-col items-center justify-center text-red-400 space-y-4">
                            <Cpu size={40} className="opacity-50" />
                            <p className="text-xs font-bold text-center">Error occurred</p>
                            <p className="text-xs text-center opacity-75">Check error message above</p>
                        </div>
                    ) : output !== null ? (
                        <pre className="text-blue-300 leading-relaxed whitespace-pre-wrap break-words">
                            {typeof output === 'string' ? output : JSON.stringify(output, null, 2)}
                        </pre>
                    ) : (
                        <div className="h-full flex flex-col items-center justify-center text-gray-500 space-y-4">
                            <Cpu size={40} className="opacity-30" />
                            <p className="text-xs font-bold text-center">Output will appear here</p>
                            <p className="text-xs text-center opacity-75">Fill in variables and click "Run Manual Test"</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}

function PromptEvaluation({ prompt, history, onResultsUpdate, onFetchHistory }: { prompt: PromptVersion, history: any[], onResultsUpdate?: (res: any) => void, onFetchHistory?: () => void }) {
    const [results, setResults] = useState<any>(null);
    const [running, setRunning] = useState(false);

    const handleRunEval = async () => {
        setRunning(true);
        try {
            const res = await fetch('/api/evaluation/run', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ prompt_id: prompt.prompt_id, version: prompt.version })
            });
            const data = await res.json();
            if (res.ok) {
                setResults(data.results);
                if (onResultsUpdate) onResultsUpdate(data.results);
                if (onFetchHistory) onFetchHistory();
            }
        } finally {
            setRunning(false);
        }
    };

    return (
        <div className="space-y-8">
            <div className="bg-gradient-to-br from-purple-50 to-pink-50 border-2 border-purple-200 rounded-3xl p-8 flex items-center justify-between">
                <div className="space-y-3">
                    <span className="text-xs font-bold text-gray-600 uppercase tracking-wider block">Success History</span>
                    {history.length > 0 ? (
                        <div className="flex flex-wrap items-center gap-3">
                            {history.slice(-10).map((h) => (
                                <div key={h.version} className="flex items-center gap-2 px-4 py-2 bg-white border-2 border-purple-200 rounded-xl shadow-sm">
                                    <span className="text-xs font-bold text-gray-600">V{h.version}</span>
                                    <span className={`text-sm font-bold ${h.accuracy >= 100 ? 'text-emerald-600' : 'text-gray-700'}`}>{h.accuracy}%</span>
                                </div>
                            ))}
                        </div>
                    ) : <span className="text-sm text-gray-500">No baseline history available.</span>}
                </div>

                <button
                    onClick={handleRunEval}
                    disabled={running}
                    className="btn-premium px-12 py-4 rounded-2xl text-sm font-bold"
                >
                    {running ? 'ANALYZING...' : 'Run Baseline Suite'}
                </button>
            </div>

            {results && (
                <div className="bg-white border-2 border-gray-200 rounded-3xl overflow-hidden shadow-xl">
                    <div className="px-10 py-8 border-b-2 border-gray-200 bg-gradient-to-r from-blue-50 to-purple-50">
                        <h4 className="text-xs font-bold text-gray-600 uppercase tracking-wider mb-2">Benchmark Score</h4>
                        <span className={`text-6xl font-black ${(results.metrics?.accuracy * 100) >= 100 ? 'text-emerald-600' : 'text-gray-900'}`}>
                            {(results.metrics?.accuracy * 100).toFixed(1)}<span className="text-2xl opacity-40 ml-2">%</span>
                        </span>
                    </div>
                    <div className="divide-y-2 divide-gray-100">
                        {results.test_cases?.map((res: any, idx: number) => (
                            <div key={idx} className="p-10 hover:bg-gray-50 transition-colors">
                                <div className="flex items-center justify-between mb-8">
                                    <div className="flex items-center gap-4">
                                        <div className={`px-4 py-2 rounded-xl text-xs font-bold ${res.passed ? 'bg-emerald-100 text-emerald-700 border-2 border-emerald-300' : 'bg-red-100 text-red-700 border-2 border-red-300'}`}>
                                            {res.passed ? 'PASSED' : 'FAILED'}
                                        </div>
                                        <span className="font-bold text-sm text-gray-500">TEST CASE {idx + 1}</span>
                                    </div>
                                </div>
                                <div className="grid grid-cols-2 gap-8">
                                    <div className="space-y-3">
                                        <span className="text-xs font-bold text-gray-600 uppercase">Input</span>
                                        <div className="bg-gray-50 p-6 rounded-2xl text-sm text-gray-700 border-2 border-gray-200">{res.input}</div>
                                    </div>
                                    <div className="space-y-3">
                                        <span className="text-xs font-bold text-gray-600 uppercase">Response</span>
                                        <div className={`bg-gray-50 p-6 rounded-2xl text-sm border-2 ${res.passed ? 'border-gray-200 text-gray-700' : 'border-red-200 text-red-700'}`}>
                                            {typeof res.actual === 'object' ? JSON.stringify(res.actual, null, 2) : res.actual}
                                        </div>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
}
