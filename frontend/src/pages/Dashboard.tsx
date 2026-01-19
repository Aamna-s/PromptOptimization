import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Sparkles, Plus, TrendingUp } from 'lucide-react';

interface Prompt {
    prompt_id: string;
    versions: number[];
    latest_version: number;
}

export default function Dashboard() {
    const [prompts, setPrompts] = useState<Prompt[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetch('/api/prompts')
            .then(res => res.json())
            .then(data => {
                if (data.prompts) {
                    setPrompts(data.prompts);
                }
                setLoading(false);
            })
            .catch(err => {
                console.error("Failed to fetch prompts", err);
                setLoading(false);
            });
    }, []);

    if (loading) return (
        <div className="min-h-screen bg-gradient-to-br from-blue-50 via-purple-50 to-pink-50 flex items-center justify-center">
            <div className="text-center space-y-4">
                <div className="w-16 h-16 mx-auto border-4 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
                <p className="text-gray-600 font-medium">Loading prompts...</p>
            </div>
        </div>
    );

    return (
        <div className="min-h-screen bg-gradient-to-br from-blue-50 via-purple-50 to-pink-50">
            {/* Header */}
            <header className="glass border-b border-white/20 sticky top-0 z-50">
                <div className="max-w-7xl mx-auto px-6 py-6">
                    <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                            <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-blue-500 to-purple-500 flex items-center justify-center shadow-lg">
                                <Sparkles size={24} className="text-white" />
                            </div>
                            <div>
                                <h1 className="text-2xl font-black text-gradient">PromptOpt</h1>
                                <p className="text-xs text-gray-500 font-medium">AI-Powered Prompt Engineering</p>
                            </div>
                        </div>

                        <button className="btn-premium px-6 py-3 rounded-xl text-sm font-bold flex items-center gap-2">
                            <Plus size={18} /> New Prompt
                        </button>
                    </div>
                </div>
            </header>

            {/* Main Content */}
            <main className="max-w-7xl mx-auto px-6 py-12">
                <div className="mb-8">
                    <h2 className="text-3xl font-black text-gray-900 mb-2">Your Prompts</h2>
                    <p className="text-gray-600">Manage and optimize your AI prompts</p>
                </div>

                {prompts.length === 0 ? (
                    <div className="card-gradient rounded-3xl p-16 text-center">
                        <div className="max-w-md mx-auto space-y-6">
                            <div className="w-20 h-20 mx-auto rounded-full bg-gradient-to-br from-gray-100 to-gray-200 flex items-center justify-center">
                                <Sparkles size={40} className="text-gray-400" />
                            </div>
                            <div>
                                <h3 className="text-xl font-bold text-gray-900 mb-2">No prompts yet</h3>
                                <p className="text-gray-600">Create your first prompt via the API to get started</p>
                            </div>
                            <button className="btn-premium px-8 py-4 rounded-xl text-sm font-bold">
                                View Documentation
                            </button>
                        </div>
                    </div>
                ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                        {prompts.map((p) => (
                            <Link
                                to={`/prompts/${p.prompt_id}`}
                                key={p.prompt_id}
                                className="card-gradient rounded-2xl p-6 group"
                            >
                                <div className="flex items-start justify-between mb-4">
                                    <div className="flex-1">
                                        <h3 className="text-lg font-bold text-gray-900 mb-1 group-hover:text-gradient transition-all">
                                            {p.prompt_id}
                                        </h3>
                                        <p className="text-sm text-gray-500">Latest: v{p.latest_version}</p>
                                    </div>
                                    <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-100 to-purple-100 flex items-center justify-center">
                                        <TrendingUp size={20} className="text-blue-600" />
                                    </div>
                                </div>

                                <div className="flex items-center gap-2 text-sm">
                                    <span className="px-3 py-1 bg-gradient-to-r from-blue-50 to-purple-50 border-2 border-blue-200 rounded-full text-blue-700 font-bold">
                                        {p.versions.length} versions
                                    </span>
                                </div>
                            </Link>
                        ))}
                    </div>
                )}
            </main>
        </div>
    );
}
