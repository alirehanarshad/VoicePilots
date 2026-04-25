import React from 'react';
import SharedNav from '../layout/SharedNav';
import SharedFooter from '../layout/SharedFooter';
import {
    Download,
    ArrowLeft,
    ShieldCheck,
    Zap,
    Globe,
    Settings,
    RefreshCw,
    CheckCircle2,
    Sparkles,
    Layers,
    Cpu,
    Lock,
    Home,
    MessageSquare,
    Brain,
    Terminal,
    Puzzle,
    ChevronRight,
    Copy,
    Activity
} from 'lucide-react';
import { motion as Motion, AnimatePresence } from 'framer-motion';

const DownloadPage = ({ onViewChange, isLoggedIn, onLogout }) => {
    const [activeTab, setActiveTab] = React.useState('Windows');
    const [copied, setCopied] = React.useState(false);

    const handleCopy = () => {
        navigator.clipboard.writeText('powershell -c "irm https://voicepilots.com/install.ps1 | iex"');
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
    };

    return (
        <div style={{ backgroundColor: '#020002' }} className="text-white min-h-screen flex flex-col font-sans selection:bg-rose-500/30 overflow-x-hidden relative">
            {/* Dynamic Background */}
            <div className="fixed inset-0 bg-[radial-gradient(circle_at_50%_0%,#1e1b4b,transparent_50%)] opacity-40 pointer-events-none" style={{ zIndex: -1 }} />
            <div className="fixed inset-0 stardust-bg opacity-20 pointer-events-none" style={{ zIndex: -1 }} />
            
            <SharedNav view="download" onViewChange={onViewChange} isLoggedIn={isLoggedIn} onLogout={onLogout} />

            <main className="flex-1 relative z-10">
                {/* ── Unique VoicePilots Hero Section ────────────────────────── */}
                <section className="relative pt-32 pb-20 px-6 flex flex-col items-center justify-center text-center overflow-hidden">
                    {/* Background Accents (Subtle) */}
                    <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full max-w-4xl h-96 bg-rose-500/10 blur-[120px] rounded-full opacity-30 pointer-events-none" />
                    
                    <Motion.div 
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.5, ease: "easeOut" }}
                        className="max-w-4xl mx-auto flex flex-col items-center relative z-10"
                    >
                        <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-rose-500/10 border border-rose-500/20 text-[10px] font-black text-rose-400 uppercase tracking-widest mb-8">
                            <Sparkles size={12} /> The Future of Desktop AI
                        </div>

                        <h1 className="text-5xl md:text-8xl font-black tracking-tight leading-[0.9] text-white uppercase italic mb-8 select-none">
                            Voice Automation <br /> 
                            <span className="bg-gradient-to-r from-rose-500 via-white to-purple-500 bg-clip-text text-transparent italic">without Limits.</span>
                        </h1>

                        <p className="max-w-2xl text-zinc-400 text-lg md:text-xl font-bold italic leading-relaxed mb-12">
                            VoicePilots transforms your desktop into an autonomous powerhouse. Execute commands, manage workflows, and automate your life—all through the power of your voice.
                        </p>
                    </Motion.div>
                </section>

                {/* ── Added Demo Section (Re-integrated but refined) ────────── */}
                <section className="pb-32 px-6">
                    <div className="max-w-5xl mx-auto">
                        <Motion.div
                            initial={{ opacity: 0, scale: 0.98 }}
                            whileInView={{ opacity: 1, scale: 1 }}
                            viewport={{ once: true }}
                            transition={{ duration: 0.6, ease: "easeOut" }}
                        >
                            <div className="relative rounded-[2.5rem] border border-white/10 bg-black/40 backdrop-blur-3xl overflow-hidden shadow-2xl p-4 md:p-8">
                                <div className="aspect-video rounded-[1.5rem] overflow-hidden bg-black group relative">
                                    <video
                                        autoPlay
                                        loop
                                        muted
                                        playsInline
                                        preload="auto"
                                        className="w-full h-full object-cover"
                                    >
                                        <source src="/voice-pilots-demo.mp4" type="video/mp4" />
                                    </video>
                                    <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity flex flex-col justify-end p-10">
                                        <div className="flex items-center gap-4">
                                            <div className="w-12 h-12 rounded-full bg-rose-500 flex items-center justify-center text-white">
                                                <Activity size={24} />
                                            </div>
                                            <div>
                                                <div className="text-white font-black italic uppercase tracking-widest text-sm">System Live</div>
                                                <div className="text-rose-400 text-xs font-bold uppercase tracking-widest opacity-80 italic">Neural Engine Sync Active</div>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </Motion.div>
                    </div>
                </section>

                {/* ── Main content starts with Quick Start ──────────────────── */}
                <section className="pt-40 pb-32 px-6 relative">
                    <div className="max-w-7xl mx-auto">
                        <div className="flex items-center gap-4 mb-10 px-4">
                            <ChevronRight size={20} className="text-emerald-500" />
                            <h2 className="text-xl font-black uppercase italic tracking-widest text-white/80">Quick Start</h2>
                        </div>

                        <Motion.div
                            initial={{ opacity: 0, y: 20 }}
                            whileInView={{ opacity: 1, y: 0 }}
                            viewport={{ once: true }}
                            transition={{ duration: 0.5 }}
                            className="bg-[#0a0a0b] border border-white/10 rounded-[2.5rem] overflow-hidden shadow-2xl relative group"
                        >
                            <div className="absolute inset-0 bg-gradient-to-br from-emerald-500/5 via-transparent to-rose-500/5 opacity-50" />
                            
                            <div className="p-6 border-b border-white/5 flex flex-wrap items-center justify-between gap-6 relative z-10 bg-white/[0.02]">
                                <div className="flex items-center gap-4">
                                    <div className="flex gap-2">
                                        <div className="w-3 h-3 rounded-full bg-[#1a1a1b]" />
                                        <div className="w-3 h-3 rounded-full bg-[#1a1a1b]" />
                                        <div className="w-3 h-3 rounded-full bg-[#1a1a1b]" />
                                    </div>
                                    <div className="ml-6 flex items-center gap-2 overflow-x-auto scrollbar-hide">
                                        {['Windows', 'macOS', 'Linux', 'One-liner'].map((tab) => (
                                            <button
                                                key={tab}
                                                onClick={() => setActiveTab(tab)}
                                                className={`px-4 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest transition-all whitespace-nowrap ${activeTab === tab ? 'bg-white/10 text-emerald-400' : 'text-zinc-500 hover:text-white'}`}
                                            >
                                                {tab}
                                            </button>
                                        ))}
                                    </div>
                                </div>
                                <div className="text-[10px] font-black uppercase tracking-widest text-emerald-500 bg-emerald-500/10 px-3 py-1 rounded-lg">BETA 2.4.0</div>
                            </div>

                            <div className="p-10 md:p-14 relative z-10">
                                {activeTab === 'Windows' && (
                                    <div className="flex flex-col items-center text-center">
                                        <h3 className="text-3xl md:text-5xl font-black uppercase italic tracking-tighter text-white mb-6">
                                            VoicePilots for Windows
                                        </h3>
                                        <p className="max-w-xl text-zinc-500 font-bold mb-12 italic text-sm md:text-lg leading-relaxed text-balance">
                                            The ultimate bridge between human thought and digital execution. Download the standalone installer to start your journey.
                                        </p>
                                        <button className="group relative px-12 py-6 bg-white text-black font-black uppercase tracking-[0.2em] text-sm rounded-[2rem] hover:bg-emerald-500 hover:text-white transition-all duration-500 flex items-center gap-4 active:scale-95 shadow-[0_0_40px_rgba(255,255,255,0.05)] hover:shadow-emerald-500/40">
                                            <Download size={24} className="group-hover:translate-y-1 transition-transform" />
                                            Download for Windows
                                        </button>
                                        <p className="mt-12 text-[10px] font-black uppercase tracking-[0.3em] text-zinc-600 italic">
                                            Version 2.4.0 • 64-bit • Windows 10+ Recommended
                                        </p>
                                    </div>
                                )}

                                {(activeTab === 'macOS' || activeTab === 'Linux') && (
                                    <div className="py-20 flex flex-col items-center text-center opacity-50">
                                        <RefreshCw size={48} className="text-zinc-600 animate-spin-slow mb-6" />
                                        <h3 className="text-4xl font-black uppercase italic tracking-tighter text-white mb-2">Coming Soon</h3>
                                        <p className="text-zinc-600 font-black uppercase tracking-widest text-[10px]">Cross-platform support in development</p>
                                    </div>
                                )}

                                {activeTab === 'One-liner' && (
                                    <div className="flex flex-col">
                                        <p className="text-zinc-500 font-bold mb-8 italic text-sm"># Works on Windows. Installs everything. You're welcome. 🚀</p>
                                        <div className="flex flex-col md:flex-row items-center justify-between bg-black/40 p-6 md:p-8 rounded-3xl border border-white/5 group/code cursor-pointer hover:border-emerald-500/30 transition-all font-mono gap-6">
                                            <div className="flex items-center gap-4 overflow-x-auto whitespace-nowrap scrollbar-hide w-full">
                                                <span className="text-emerald-500 font-black shrink-0 text-xl md:text-2xl">$</span>
                                                <code className="text-white text-base md:text-2xl font-bold tracking-tight">
                                                    powershell -c "irm https://voicepilots.com/install.ps1 | iex"
                                                </code>
                                            </div>
                                            <button 
                                                onClick={handleCopy}
                                                className="shrink-0 p-4 bg-white/5 hover:bg-white/10 rounded-2xl text-zinc-400 hover:text-white transition-all active:scale-90"
                                            >
                                                {copied ? <CheckCircle2 size={24} className="text-emerald-500" /> : <Copy size={24} />}
                                            </button>
                                        </div>
                                        <p className="mt-8 text-center text-zinc-600 text-[10px] font-black uppercase tracking-widest italic leading-relaxed">
                                            The one-liner installs Node.js and everything else for you via PowerShell.
                                        </p>
                                    </div>
                                )}
                            </div>
                        </Motion.div>
                    </div>
                </section>

                {/* ── Capabilities Section ────────────────────────────────────── */}
                <section className="py-20 px-6">
                    <div className="max-w-7xl mx-auto">
                        <div className="flex items-center gap-4 mb-16 px-4">
                            <ChevronRight size={20} className="text-rose-500" />
                            <h2 className="text-xl font-black uppercase italic tracking-widest text-white/80">Capabilities</h2>
                        </div>

                        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8 text-balance">
                            {[
                                { icon: <Activity />, title: "Low-Latency Voice", desc: "Instant response times with custom-tuned neural vocal recognition." },
                                { icon: <Home />, title: "Native Desktop Power", desc: "Runs directly on your machine. Total privacy. Total performance." },
                                { icon: <Brain />, title: "Contextual Memory", desc: "Learns your specific workflows, folder structures, and daily routines." },
                                { icon: <Globe />, title: "Agentic Browsing", desc: "Your agent navigates the web, extracts data, and acts on your behalf." },
                                { icon: <Terminal />, title: "System Execution", desc: "Full terminal and shell access via voice commands with built-in safety." },
                                { icon: <Puzzle />, title: "Custom Workforce", desc: "Plugin architecture to build and deploy custom skills for any mission." }
                            ].map((feature, i) => (
                                <Motion.div
                                    key={i}
                                    initial={{ opacity: 0, scale: 0.95 }}
                                    whileInView={{ opacity: 1, scale: 1 }}
                                    viewport={{ once: true }}
                                    transition={{ delay: i * 0.1 }}
                                    className="p-10 bg-white/[0.03] backdrop-blur-xl border border-white/5 rounded-[3rem] hover:border-rose-500/30 transition-all duration-700 group hover:-translate-y-2"
                                >
                                    <div className="w-16 h-16 bg-rose-500/10 rounded-2xl flex items-center justify-center text-rose-500 mb-8 group-hover:scale-110 group-hover:bg-emerald-500/10 group-hover:text-emerald-500 transition-all">
                                        {feature.icon}
                                    </div>
                                    <h3 className="text-2xl font-black text-white uppercase italic tracking-tighter mb-4">{feature.title}</h3>
                                    <p className="text-zinc-500 text-sm font-bold leading-relaxed italic">{feature.desc}</p>
                                </Motion.div>
                            ))}
                        </div>
                    </div>
                </section>

                {/* ── Precision Engineering Section ──────────────────── */}
                <section className="py-40 px-6 relative overflow-hidden">
                    <div className="max-w-7xl mx-auto grid lg:grid-cols-2 gap-24 items-center">
                        <div className="relative order-2 lg:order-1">
                            {/* Decorative Frame */}
                            <div className="absolute -inset-10 bg-rose-500/10 rounded-full blur-[100px] opacity-30" />
                            <div className="relative rounded-[4rem] overflow-hidden border border-white/10 p-5 bg-white/[0.02] backdrop-blur-md group">
                                <Motion.img
                                    initial={{ scale: 1.1, opacity: 0.5 }}
                                    whileInView={{ scale: 1, opacity: 1 }}
                                    viewport={{ once: true }}
                                    transition={{ duration: 2 }}
                                    src="/engine_render.png"
                                    alt="Precision Engine"
                                    className="w-full h-auto rounded-[3rem] transform group-hover:scale-105 transition-transform duration-[3s] ease-out"
                                />
                                <div className="absolute inset-x-12 bottom-12 flex justify-between gap-6">
                                    <div className="p-6 flex-1 rounded-3xl bg-black/80 backdrop-blur-2xl border border-white/10 hover:border-emerald-500/30 transition-all">
                                        <div className="text-zinc-500 text-[8px] font-black uppercase tracking-widest mb-1">Response Time</div>
                                        <div className="text-emerald-400 text-3xl font-black italic">14ms</div>
                                    </div>
                                    <div className="p-6 flex-1 rounded-3xl bg-black/80 backdrop-blur-2xl border border-white/10 hover:border-rose-500/30 transition-all">
                                        <div className="text-zinc-500 text-[8px] font-black uppercase tracking-widest mb-1">Throughput</div>
                                        <div className="text-rose-400 text-3xl font-black italic">99.9%</div>
                                    </div>
                                </div>
                            </div>
                        </div>

                        <div className="order-1 lg:order-2 space-y-12">
                            <div className="inline-flex items-center gap-3 px-5 py-2 rounded-2xl bg-rose-500/10 border border-rose-500/20 text-[10px] font-black text-rose-400 uppercase tracking-widest italic holographic-sheen">
                                <Cpu size={14} /> Neural Core V3.2
                            </div>
                            <h2 className="text-5xl md:text-8xl font-black uppercase italic tracking-tighter leading-[0.85] text-white">
                                Performance <br /> without <span className="text-zinc-500 line-through decoration-rose-500/50">limits.</span>
                            </h2>
                            <p className="text-zinc-400 text-lg font-bold leading-relaxed max-w-lg italic">
                                Designed for the infinite scale of human innovation. Our engine leverages custom neural acceleration and distributed context windowing.
                            </p>
                        </div>
                    </div>
                </section>

                {/* ── Global Infrastructure Section ─────────────────── */}
                <section className="relative py-40 px-6 flex items-center justify-center overflow-hidden">
                    <div className="absolute inset-0">
                        <img
                            src="/investor_banner.png"
                            alt="Global Infrastructure"
                            className="w-full h-full object-cover opacity-20"
                        />
                        <div className="absolute inset-0 bg-gradient-to-b from-[#020002] via-transparent to-[#020002]" />
                    </div>

                    <div className="relative text-center max-w-2xl z-10 px-6">
                        <Motion.h2 
                            initial={{ opacity: 0, y: 30 }}
                            whileInView={{ opacity: 1, y: 0 }}
                            viewport={{ once: true }}
                            className="text-4xl md:text-7xl font-black uppercase italic tracking-tighter mb-10 leading-[0.9] text-white"
                        >
                            Infrastructure <br /> built for <span className="text-emerald-500">Speed.</span>
                        </Motion.h2>
                        <p className="text-zinc-400 font-bold text-lg mb-16 italic leading-relaxed">
                            Resilient, distributed, and hyper-optimized. Powering millions of autonomous actions across 12 global regions.
                        </p>
                        <div className="flex flex-wrap justify-center gap-10 opacity-60">
                            <div className="flex items-center gap-3 font-black tracking-widest text-[10px] italic uppercase text-white"><Globe size={18} className="text-emerald-500" /> 12 Regions</div>
                            <div className="flex items-center gap-3 font-black tracking-widest text-[10px] italic uppercase text-white"><Zap size={18} className="text-amber-500" /> 99.99% Uptime</div>
                            <div className="flex items-center gap-3 font-black tracking-widest text-[10px] italic uppercase text-white"><ShieldCheck size={18} className="text-rose-500" /> SOC2 Compliant</div>
                        </div>
                    </div>
                </section>

                {/* ── Return to Core ── */}
                <section className="py-20 px-6 text-center">
                    <button
                        onClick={() => onViewChange('landing')}
                        className="inline-flex items-center gap-3 text-[10px] font-black uppercase tracking-[0.4em] text-zinc-500 hover:text-white transition-all italic group"
                    >
                        <ArrowLeft size={16} className="group-hover:-translate-x-2 transition-transform" /> Return to core
                    </button>
                </section>
            </main>

            <SharedFooter onViewChange={onViewChange} />
        </div>
    );
};

export default DownloadPage;
