import React from 'react';
import { LampDesk, ShieldCheck, Zap, ArrowRight, Check, Sparkles, Brain, Lock } from 'lucide-react';
import { Link } from 'react-router-dom';

const Header = () => {
    return (
        <header className="fixed top-0 left-0 right-0 z-50 backdrop-blur-xl bg-slate-900/80 border-b border-slate-800/50">
            <nav className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex items-center justify-between h-20">
                    <div className="flex items-center gap-3">
                        <div className="w-[30px] h-[30px] bg-gradient-to-br from-indigo-500 to-purple-600 rounded-lg flex items-center justify-center">
                            <Brain className="w-5 h-5 text-white" />
                        </div>
                        <span className="text-xl font-bold bg-gradient-to-r from-white to-slate-300 bg-clip-text text-transparent">DataMind AI</span>
                    </div>
                    <div className="flex items-center gap-4">
                        <a href="#pricing" className="text-slate-300 hover:text-white transition-colors text-sm font-medium hidden sm:block">
                            Pricing
                        </a>
                        <Link to="/login" className="bg-gradient-to-r from-indigo-500 to-purple-600 text-white font-semibold py-2.5 px-6 rounded-full hover:shadow-lg hover:shadow-indigo-500/50 transition-all duration-300 text-sm">
                            Login
                        </Link>
                    </div>
                </div>
            </nav>
        </header>
    );
};

const Hero = () => {
    return (
        <section className="relative pt-32 pb-20 sm:pt-40 sm:pb-32 overflow-hidden">
            
            <div className="absolute top-0 left-1/4 w-96 h-96 bg-indigo-500/30 rounded-full blur-3xl animate-pulse"></div>
            <div className="absolute top-20 right-1/4 w-96 h-96 bg-purple-500/20 rounded-full blur-3xl animate-pulse delay-1000"></div>
            
            
            <div className="absolute inset-0 bg-[linear-gradient(to_right,#80808012_1px,transparent_1px),linear-gradient(to_bottom,#80808012_1px,transparent_1px)] bg-[size:24px_24px]"></div>
            
            <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 relative">
                
                <div className="flex justify-center mb-8">
                    <div className="inline-flex items-center gap-2 bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 rounded-full px-4 py-2">
                        <Sparkles className="w-4 h-4 text-indigo-400" />
                        <span className="text-sm text-slate-300">Powered by Advanced AI Technology</span>
                    </div>
                </div>

                <h1 className="text-5xl sm:text-6xl lg:text-7xl font-bold text-center tracking-tight">
                    <span className="block text-white">Unlock Insights from</span>
                    <span className="block bg-gradient-to-r from-indigo-400 via-purple-400 to-pink-400 bg-clip-text text-transparent mt-2">
                        Your Documents, Instantly
                    </span>
                </h1>
                
                <p className="mt-8 text-xl text-slate-400 max-w-3xl mx-auto text-center leading-relaxed">
                    Transform large documents, images, and data into actionable intelligence with our multimodal RAG system. Ask questions, get summaries, and discover insights in seconds.
                </p>
                
                <div className="mt-12 flex flex-col sm:flex-row justify-center gap-4">
                    <a href="#pricing" className="group bg-gradient-to-r from-indigo-500 to-purple-600 text-white font-semibold py-4 px-8 rounded-full hover:shadow-2xl hover:shadow-indigo-500/50 transition-all duration-300 transform hover:scale-105 flex items-center justify-center gap-2">
                        Get Started Free
                        <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
                    </a>
                    <a href="#demo" className="group bg-slate-800/50 backdrop-blur-sm border border-slate-700/50 text-white font-semibold py-4 px-8 rounded-full hover:bg-slate-800 transition-all duration-300 flex items-center justify-center gap-2">
                        Watch Demo
                        <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                            <path d="M6.3 2.841A1.5 1.5 0 004 4.11V15.89a1.5 1.5 0 002.3 1.269l9.344-5.89a1.5 1.5 0 000-2.538L6.3 2.84z" />
                        </svg>
                    </a>
                </div>

                
                <div className="mt-20 grid grid-cols-2 md:grid-cols-4 gap-8 max-w-4xl mx-auto">
                    {[
                        { value: '89%', label: 'Accuracy' },
                        { value: '10x', label: 'Faster' },
                        { value: '50K+', label: 'Documents' },
                        { value: '24/7', label: 'Support' }
                    ].map((stat, i) => (
                        <div key={i} className="text-center">
                            <div className="text-3xl font-bold bg-gradient-to-r from-indigo-400 to-purple-400 bg-clip-text text-transparent">{stat.value}</div>
                            <div className="text-slate-400 text-sm mt-1">{stat.label}</div>
                        </div>
                    ))}
                </div>
            </div>
        </section>
    );
};

const FeatureCard = ({ icon: Icon, title, description, delay }) => (
    <div className="group relative bg-slate-800/30 backdrop-blur-sm p-8 rounded-3xl border border-slate-700/50 hover:border-indigo-500/50 transition-all duration-300 hover:shadow-xl hover:shadow-indigo-500/10">
        <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/5 to-purple-500/5 rounded-3xl opacity-0 group-hover:opacity-100 transition-opacity"></div>
        <div className="relative">
            <div className="w-14 h-14 bg-gradient-to-br from-indigo-500/20 to-purple-500/20 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                <Icon className="w-7 h-7 text-indigo-400" />
            </div>
            <h3 className="text-xl font-bold text-white mb-3">{title}</h3>
            <p className="text-slate-400 leading-relaxed">{description}</p>
        </div>
    </div>
);

const Features = () => {
    return (
        <section className="py-24 sm:py-32 relative">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="text-center max-w-3xl mx-auto mb-16">
                    <h2 className="text-4xl sm:text-5xl font-bold text-white mb-6">
                        A smarter way to work with your data
                    </h2>
                    <p className="text-xl text-slate-400">
                        Go beyond simple text search. Understand context, visuals, and structure with cutting-edge AI.
                    </p>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
                    <FeatureCard 
                        icon={LampDesk}
                        title="Multimodal Understanding"
                        description="Analyze text, charts, images, and tables within your documents for comprehensive insights."
                        delay={0}
                    />
                    <FeatureCard 
                        icon={Zap}
                        title="Lightning-Fast Inference"
                        description="Get answers and summaries in seconds, not hours. Our optimized RAG pipeline is built for speed."
                        delay={100}
                    />
                    <FeatureCard 
                        icon={ShieldCheck}
                        title="Secure & Scalable"
                        description="Enterprise-grade security and a cloud-native architecture that grows with your needs."
                        delay={200}
                    />
                </div>

                
                <div className="mt-24 grid grid-cols-1 md:grid-cols-2 gap-8">
                    <div className="bg-gradient-to-br from-slate-800/50 to-slate-800/30 backdrop-blur-sm p-10 rounded-3xl border border-slate-700/50">
                        <Lock className="w-10 h-10 text-indigo-400 mb-4" />
                        <h3 className="text-2xl font-bold text-white mb-3">Privacy First</h3>
                        <p className="text-slate-400 leading-relaxed">Your data stays yours. We use end-to-end encryption and never train on your documents.</p>
                    </div>
                    <div className="bg-gradient-to-br from-slate-800/50 to-slate-800/30 backdrop-blur-sm p-10 rounded-3xl border border-slate-700/50">
                        <Brain className="w-10 h-10 text-purple-400 mb-4" />
                        <h3 className="text-2xl font-bold text-white mb-3">Continuous Learning</h3>
                        <p className="text-slate-400 leading-relaxed">Our AI improves with every query, delivering increasingly accurate and contextual responses.</p>
                    </div>
                </div>
            </div>
        </section>
    );
};

const PricingCard = ({ plan, price, description, features, buttonText = "Get Started", isFeatured = false }) => {
    const cardClasses = isFeatured 
        ? "bg-gradient-to-br from-slate-800 to-slate-800/80 border-2 border-indigo-500 transform lg:scale-105 shadow-2xl shadow-indigo-500/20" 
        : "bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 hover:border-slate-600/50";
    
    const buttonClasses = isFeatured
        ? "bg-gradient-to-r from-indigo-500 to-purple-600 hover:shadow-lg hover:shadow-indigo-500/50"
        : "bg-slate-700 hover:bg-slate-600";
        
    return (
        <div className={`p-8 rounded-3xl relative transition-all duration-300 hover:scale-105 ${cardClasses}`}>
            {isFeatured && (
                <div className="absolute -top-5 left-1/2 -translate-x-1/2 bg-gradient-to-r from-indigo-500 to-purple-600 text-white text-xs font-bold px-4 py-2 rounded-full uppercase tracking-wider shadow-lg">
                    Most Popular
                </div>
            )}
            <h3 className="text-2xl font-bold text-white">{plan}</h3>
            <p className="mt-4 text-slate-400 h-12 text-sm">{description}</p>
            <div className="mt-6 flex items-baseline">
                <span className="text-5xl font-extrabold bg-gradient-to-r from-white to-slate-300 bg-clip-text text-transparent">{price}</span>
                {price !== "Custom" && <span className="text-base font-medium text-slate-400 ml-2">/ month</span>}
            </div>
            <ul className="mt-8 space-y-4">
                {features.map((feature, index) => (
                    <li key={index} className="flex items-start gap-3">
                        <div className="mt-0.5 flex-shrink-0">
                            <Check className="w-5 h-5 text-indigo-400" />
                        </div>
                        <span className="text-slate-300 text-sm">{feature}</span>
                    </li>
                ))}
            </ul>
            <button className={`w-full mt-10 py-3.5 px-6 rounded-full font-semibold text-white transition-all duration-300 ${buttonClasses}`}>
                {buttonText}
            </button>
        </div>
    );
};

const Pricing = () => {
    return (
        <section id="pricing" className="py-24 sm:py-32 relative">
            <div className="absolute inset-0 bg-gradient-to-b from-transparent via-indigo-500/5 to-transparent"></div>
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative">
                <div className="text-center max-w-3xl mx-auto mb-16">
                    <h2 className="text-4xl sm:text-5xl font-bold text-white mb-6">
                        Simple, Transparent Pricing
                    </h2>
                    <p className="text-xl text-slate-400">
                        Choose the plan that's right for you. No hidden fees.
                    </p>
                </div>
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 items-center">
                    <PricingCard 
                        plan="Starter"
                        price="$12"
                        description="Perfect for individuals and small teams just getting started."
                        features={[
                            "Up to 1,000 pages/month",
                            "2 GB of storage",
                            "Standard RAG model",
                            "Email support",
                            "Basic analytics"
                        ]}
                    />
                    <PricingCard 
                        plan="Pro"
                        price="$39"
                        description="For growing teams that need more power and collaboration."
                        features={[
                            "Up to 10,000 pages/month",
                            "20 GB of storage",
                            "Advanced Multimodal RAG",
                            "API Access",
                            "Priority email support",
                            "Advanced analytics",
                            "Custom integrations"
                        ]}
                        isFeatured={true}
                    />
                    <PricingCard 
                        plan="Enterprise"
                        price="Custom"
                        description="For organizations with custom needs and security requirements."
                        features={[
                            "Unlimited pages & storage",
                            "Dedicated infrastructure",
                            "Single Sign-On (SSO)",
                            "24/7 priority support",
                            "Custom model training",
                            "SLA guarantee"
                        ]}
                        buttonText="Contact Sales"
                    />
                </div>
            </div>
        </section>
    );
};

const Footer = () => {
    return (
        <footer className="border-t border-slate-800/50 mt-20 backdrop-blur-sm">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
                <div className="flex flex-col md:flex-row justify-between items-center gap-4">
                    <div className="flex items-center gap-3">
                        <div className="w-8 h-8 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-lg flex items-center justify-center">
                            <Brain className="w-5 h-5 text-white" />
                        </div>
                        <span className="text-lg font-bold text-white">DataMind AI</span>
                    </div>
                    <p className="text-slate-400 text-sm">
                        &copy; {new Date().getFullYear()} DataMind AI. All rights reserved.
                    </p>
                    <div className="flex gap-6 text-slate-400 text-sm">
                        <a href="#" className="hover:text-white transition-colors">Privacy</a>
                        <a href="#" className="hover:text-white transition-colors">Terms</a>
                        <a href="#" className="hover:text-white transition-colors">Contact</a>
                    </div>
                </div>
            </div>
        </footer>
    );
};

export default function LandingPage() {
    return (
        <div className="bg-slate-900 text-slate-100 min-h-screen font-sans antialiased">
            <div className="relative isolate overflow-hidden">
                <Header />
                <main>
                    <Hero />
                    <Features />
                    <Pricing />
                </main>
                <Footer />
            </div>
        </div>
    );
}