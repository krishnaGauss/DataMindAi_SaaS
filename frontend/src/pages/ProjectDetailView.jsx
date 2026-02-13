import React, { useState, useEffect, useRef } from 'react';
import { useAuth } from '../hooks/useAuth';
import { useNavigate, useParams, useLocation } from 'react-router-dom';
import { playgroundService } from '../services/playgroundService';
import { Button } from '../components/common/Button';
import { ArrowLeft, Upload, Link as LinkIcon, FileText, Loader, CheckCircle, AlertTriangle, X, MessageCircle, Send, Database } from 'lucide-react';
import { jwtDecode } from 'jwt-decode';

const ProjectDetailView = () => {
    const { logout, token } = useAuth();
    const navigate = useNavigate();
    const { projectId } = useParams();
    const location = useLocation();

    
    const getUserId = () => {
        try {
            if (token) {
                const decoded = jwtDecode(token);
                return decoded.user_id || null;
            }
        } catch (e) {
            console.error("Failed to decode JWT token:", e);
        }
        return null;
    };

    const userId = getUserId();
    
    const projectInitialData = location.state?.project || {};

    const [project, setProject] = useState(projectInitialData);
    const [credentials, setCredentials] = useState({ clientId: '', clientSecret: '' });

    const [error, setError] = useState('');
    const [successMsg, setSuccessMsg] = useState('');

    const [files, setFiles] = useState([]);
    const [urlInput, setUrlInput] = useState('');
    const [urls, setUrls] = useState([]);
    const [processing, setProcessing] = useState(false);

    const [activeTab, setActiveTab] = useState('sources'); // 'sources' | 'chat'

    const [chatToken, setChatToken] = useState('');
    const [chatMessages, setChatMessages] = useState([]);
    const [chatInput, setChatInput] = useState('');
    const [chatLoading, setChatLoading] = useState(false);
    const [chatError, setChatError] = useState('');
    const [tokenLoading, setTokenLoading] = useState(false);
    const chatEndRef = useRef(null);


    const fetchProjectDetails = async () => {
        if (!projectId) return;
        
        try {
            if (credentials.clientId && credentials.clientSecret) {
                const data = await playgroundService.getProjectDetails(
                    projectId, 
                    credentials.clientId, 
                    credentials.clientSecret
                );
                setProject(data);
            } 
            else if (userId) {
                const data = await playgroundService.getProjectSourcesByUser(projectId, userId);
                setProject(prev => ({
                    ...prev,
                    ...data
                }));
            }
        } catch (err) {
            console.error("Failed to fetch project details:", err);
            if (!project.name) setError("Failed to load project details.");
        }
    };

    /**
     * Load credentials from sessionStorage on mount
     */
    useEffect(() => {
        const storedClientId = sessionStorage.getItem('playground_client_id');
        const storedClientSecret = sessionStorage.getItem('playground_client_secret');
        if (storedClientId && storedClientSecret) {
            setCredentials({ clientId: storedClientId, clientSecret: storedClientSecret });
        }
    }, []);

    /**
     * Trigger fetch once credentials or userId are available
     */
    useEffect(() => {
        if ((credentials.clientId && credentials.clientSecret) || userId) {
            fetchProjectDetails();
        }
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [credentials, projectId, userId]);

    const handleFileChange = (e) => {
        if (e.target.files) {
            setFiles(Array.from(e.target.files));
        }
    };

    const handleAddUrl = () => {
        if (urlInput && !urls.includes(urlInput)) {
            setUrls([...urls, urlInput]);
            setUrlInput('');
        }
    };

    const removeUrl = (urlToRemove) => {
        setUrls(urls.filter(u => u !== urlToRemove));
    };

    const handleProcessData = async () => {
        if (files.length === 0 && urls.length === 0) {
            setError("Please upload files or add URLs first.");
            return;
        }

        setProcessing(true);
        setError('');
        setSuccessMsg('');

        try {
            if (files.length > 0) {
                await playgroundService.ingestFiles(
                    projectId, 
                    files, 
                    credentials.clientId, 
                    credentials.clientSecret
                );
            }

            if (urls.length > 0) {
                await playgroundService.ingestUrls(
                    projectId,
                    urls,
                    credentials.clientId,
                    credentials.clientSecret
                );
            }

            setSuccessMsg("Data processed successfully! Sources are being indexed.");
            setFiles([]);
            setUrls([]);
            
            await fetchProjectDetails();
            
        } catch (err) {
            setError(err.message);
        } finally {
            setProcessing(false);
        }
    };

    /**
     * Scroll chat to bottom when new messages arrive
     */
    useEffect(() => {
        chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [chatMessages]);

    /**
     * Exchange credentials for a chat token
     */
    const handleGetChatToken = async () => {
        if (!credentials.clientId || !credentials.clientSecret) {
            setChatError('Please regenerate your credentials from the Playground first.');
            return;
        }

        setTokenLoading(true);
        setChatError('');

        try {
            const response = await playgroundService.exchangeToken(
                credentials.clientId,
                credentials.clientSecret,
                projectId
            );
            setChatToken(response.access_token);
            setChatMessages([{
                type: 'system',
                content: 'Connected! You can now chat with your project data.'
            }]);
        } catch (err) {
            setChatError(err.message);
        } finally {
            setTokenLoading(false);
        }
    };

    /**
     * Send a chat message
     */
    const handleSendMessage = async () => {
        if (!chatInput.trim() || !chatToken) return;

        const userMessage = chatInput.trim();
        setChatInput('');
        setChatMessages(prev => [...prev, { type: 'user', content: userMessage }]);
        setChatLoading(true);
        setChatError('');

        try {
            const response = await playgroundService.sendPluginChatMessage(chatToken, userMessage);
            setChatMessages(prev => [...prev, { 
                type: 'assistant', 
                content: response.response,
                sources: response.sources || []
            }]);
        } catch (err) {
            if (err.message.includes('expired')) {
                setChatToken('');
                setChatError('Session expired. Please reconnect.');
            } else {
                setChatMessages(prev => [...prev, { 
                    type: 'error', 
                    content: err.message 
                }]);
            }
        } finally {
            setChatLoading(false);
        }
    };

    /**
     * Handle Enter key in chat input
     */
    const handleChatKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSendMessage();
        }
    };


    return (
        <div className="min-h-screen bg-slate-50">
            <div className="bg-white border-b border-slate-200 px-6 py-4 flex justify-between items-center">
                <div className="flex items-center gap-4">
                    <button onClick={() => navigate('/playground')} className="text-slate-500 hover:text-slate-700">
                        <ArrowLeft className="w-5 h-5" />
                    </button>
                    <div>
                        <h1 className="text-xl font-bold text-slate-800">{project.name || 'Project Details'}</h1>
                        <p className="text-xs text-slate-500 font-mono">ID: {projectId}</p>
                    </div>
                </div>
                <div className="flex gap-3">
                    <Button onClick={logout} variant="danger">Logout</Button>
                </div>
            </div>

            <div className="max-w-6xl mx-auto p-6">
                
                {!credentials.clientSecret && (
                    <div className="mb-6 bg-blue-50 border border-blue-200 rounded-lg p-4 flex items-start gap-3">
                        <AlertTriangle className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
                        <div>
                            <p className="text-sm text-blue-800 font-medium">View Only Mode</p>
                            <p className="text-sm text-blue-600 mt-1">
                                You need to regenerate your Client Secret from the Playground to upload files or URLs. <button onClick={() => navigate('/playground')} className="underline font-medium">Go to Playground</button>
                            </p>
                        </div>
                    </div>
                )}

                <div className="mb-6 border-b border-slate-200">
                    <nav className="flex gap-4" aria-label="Tabs">
                        <button
                            onClick={() => setActiveTab('sources')}
                            className={`py-3 px-1 border-b-2 font-medium text-sm flex items-center gap-2 transition-colors ${
                                activeTab === 'sources'
                                    ? 'border-blue-600 text-blue-600'
                                    : 'border-transparent text-slate-500 hover:text-slate-700 hover:border-slate-300'
                            }`}
                        >
                            <Database className="w-4 h-4" />
                            Sources
                        </button>
                        <button
                            onClick={() => setActiveTab('chat')}
                            className={`py-3 px-1 border-b-2 font-medium text-sm flex items-center gap-2 transition-colors ${
                                activeTab === 'chat'
                                    ? 'border-blue-600 text-blue-600'
                                    : 'border-transparent text-slate-500 hover:text-slate-700 hover:border-slate-300'
                            }`}
                        >
                            <MessageCircle className="w-4 h-4" />
                            Chat Preview
                        </button>
                    </nav>
                </div>

                {activeTab === 'sources' && (
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                
                <div className="lg:col-span-2 space-y-6">
                    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                        <h2 className="text-lg font-semibold text-slate-800 mb-4 flex items-center gap-2">
                             <Upload className="w-5 h-5 text-blue-600" />
                             Upload Documents
                        </h2>
                        
                        <div className="border-2 border-dashed border-slate-300 rounded-lg p-8 text-center hover:border-blue-500 transition-colors bg-slate-50">
                             <input 
                                type="file" 
                                multiple 
                                accept=".pdf,.csv"
                                onChange={handleFileChange}
                                className="hidden" 
                                id="file-upload"
                            />
                            <label htmlFor="file-upload" className="cursor-pointer flex flex-col items-center">
                                <FileText className="w-10 h-10 text-slate-400 mb-3" />
                                <span className="text-sm font-medium text-slate-700">
                                    {files.length > 0 ? `${files.length} file(s) selected` : "Drop PDF or CSV files here, or click to browse"}
                                </span>
                                <span className="text-xs text-slate-500 mt-1">
                                    Support for large files with automatic batch processing
                                </span>
                            </label>
                        </div>
                        {files.length > 0 && (
                            <div className="mt-4 space-y-2">
                                {files.map((f, i) => (
                                    <div key={i} className="flex items-center justify-between bg-blue-50 px-3 py-2 rounded text-sm text-blue-700">
                                        <span className="truncate">{f.name}</span>
                                        <button onClick={() => setFiles(files.filter((_, idx) => idx !== i))}>
                                            <X className="w-4 h-4 hover:text-blue-900" />
                                        </button>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>

                    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                        <h2 className="text-lg font-semibold text-slate-800 mb-4 flex items-center gap-2">
                             <LinkIcon className="w-5 h-5 text-purple-600" />
                             Add Web Sources
                        </h2>
                        
                        <div className="flex gap-2 mb-4">
                            <input 
                                type="url" 
                                value={urlInput}
                                onChange={(e) => setUrlInput(e.target.value)}
                                placeholder="https://example.com/docs"
                                className="flex-1 px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-purple-500"
                                onKeyDown={(e) => e.key === 'Enter' && handleAddUrl()}
                            />
                            <Button onClick={handleAddUrl} variant="secondary">Add</Button>
                        </div>

                        {urls.length > 0 && (
                            <div className="space-y-2">
                                {urls.map((u, i) => (
                                    <div key={i} className="flex items-center justify-between bg-purple-50 px-3 py-2 rounded text-sm text-purple-700">
                                        <span className="truncate">{u}</span>
                                        <button onClick={() => removeUrl(u)}>
                                            <X className="w-4 h-4 hover:text-purple-900" />
                                        </button>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>

                    <div className="flex flex-col gap-4">
                        {error && (
                            <div className="p-4 bg-red-50 text-red-700 rounded-lg flex items-center gap-2">
                                <AlertTriangle className="w-5 h-5 flex-shrink-0" />
                                {error}
                            </div>
                        )}
                        {successMsg && (
                            <div className="p-4 bg-green-50 text-green-700 rounded-lg flex items-center gap-2">
                                <CheckCircle className="w-5 h-5 flex-shrink-0" />
                                {successMsg}
                            </div>
                        )}

                        <Button 
                            onClick={handleProcessData} 
                            disabled={processing || (files.length === 0 && urls.length === 0) || !credentials.clientSecret}
                            className="w-full py-3 text-lg font-medium shadow-sm hover:shadow-md transition-all"
                        >
                            {processing ? (
                                <span className="flex items-center justify-center gap-2">
                                    <Loader className="w-5 h-5 animate-spin" />
                                    Processing & Embedding Data...
                                </span>
                            ) : !credentials.clientSecret ? (
                                "Regenerate Secret to Upload"
                            ) : (
                                "Process Data & Index"
                            )}
                        </Button>
                    </div>
                </div>

                <div className="space-y-6">
                    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 h-full">
                         <h2 className="text-lg font-semibold text-slate-800 mb-4">Indexed Sources</h2>
                         
                         {(!project.source_files?.length && !project.source_urls?.length) ? (
                            <p className="text-sm text-slate-500 italic">
                                Newly processed files will appear here after indexing completes.
                            </p>
                         ) : (
                             <div className="space-y-4">
                                {project.source_files?.length > 0 && (
                                    <div>
                                        <h3 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Files</h3>
                                        <ul className="space-y-2">
                                            {project.source_files.map((file, idx) => (
                                                <li key={idx} className="text-sm text-slate-700 flex items-center gap-2">
                                                    <FileText className="w-4 h-4 text-blue-500" />
                                                    <span className="truncate" title={file}>{file}</span>
                                                </li>
                                            ))}
                                        </ul>
                                    </div>
                                )}
                                
                                {project.source_urls?.length > 0 && (
                                    <div>
                                        <h3 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2 mt-4">Web URLs</h3>
                                        <ul className="space-y-2">
                                            {project.source_urls.map((url, idx) => (
                                                <li key={idx} className="text-sm text-slate-700 flex items-center gap-2">
                                                    <LinkIcon className="w-4 h-4 text-purple-500" />
                                                    <a href={url} target="_blank" rel="noopener noreferrer" className="truncate hover:underline text-blue-600" title={url}>
                                                        {url}
                                                    </a>
                                                </li>
                                            ))}
                                        </ul>
                                    </div>
                                )}
                             </div>
                         )}
                    </div>
                </div>

                </div>
                )}

                {activeTab === 'chat' && (
                <div className="bg-white rounded-xl shadow-sm border border-slate-200 flex flex-col" style={{ height: '70vh' }}>
                    <div className="px-6 py-4 border-b border-slate-200 flex justify-between items-center">
                        <div>
                            <h2 className="text-lg font-semibold text-slate-800 flex items-center gap-2">
                                <MessageCircle className="w-5 h-5 text-blue-600" />
                                Chat Preview
                            </h2>
                            <p className="text-xs text-slate-500 mt-1">
                                Test your RAG chatbot with the indexed data
                            </p>
                        </div>
                        {!chatToken && (
                            <Button 
                                onClick={handleGetChatToken} 
                                disabled={tokenLoading || !credentials.clientSecret}
                                className="flex items-center gap-2"
                            >
                                {tokenLoading ? (
                                    <><Loader className="w-4 h-4 animate-spin" /> Connecting...</>
                                ) : (
                                    'Connect to Chat'
                                )}
                            </Button>
                        )}
                        {chatToken && (
                            <span className="text-xs text-green-600 bg-green-50 px-2 py-1 rounded-full flex items-center gap-1">
                                <CheckCircle className="w-3 h-3" /> Connected
                            </span>
                        )}
                    </div>

                    {chatError && (
                        <div className="mx-6 mt-4 p-3 bg-red-50 text-red-700 rounded-lg text-sm flex items-center gap-2">
                            <AlertTriangle className="w-4 h-4" />
                            {chatError}
                        </div>
                    )}

                    <div className="flex-1 overflow-y-auto p-6 space-y-4">
                        {!chatToken && !chatError && (
                            <div className="h-full flex items-center justify-center">
                                <div className="text-center text-slate-400">
                                    <MessageCircle className="w-12 h-12 mx-auto mb-3 opacity-50" />
                                    <p className="text-sm">Click "Connect to Chat" to start</p>
                                    {!credentials.clientSecret && (
                                        <p className="text-xs mt-2">
                                            Note: Requires credentials from Playground
                                        </p>
                                    )}
                                </div>
                            </div>
                        )}

                        {chatMessages.map((msg, idx) => (
                            <div key={idx} className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}>
                                <div className={`max-w-[80%] rounded-2xl px-4 py-2 ${
                                    msg.type === 'user' 
                                        ? 'bg-blue-600 text-white rounded-br-md' 
                                        : msg.type === 'system'
                                        ? 'bg-slate-100 text-slate-600 text-sm italic'
                                        : msg.type === 'error'
                                        ? 'bg-red-50 text-red-700'
                                        : 'bg-slate-100 text-slate-800 rounded-bl-md'
                                }`}>
                                    <p className="whitespace-pre-wrap">{msg.content}</p>
                                    {msg.sources && msg.sources.length > 0 && (
                                        <div className="mt-2 pt-2 border-t border-slate-200">
                                            <p className="text-xs text-slate-500 mb-1">Sources:</p>
                                            <ul className="text-xs text-slate-500">
                                                {msg.sources.map((src, i) => (
                                                    <li key={i} className="truncate">• {src.filename}</li>
                                                ))}
                                            </ul>
                                        </div>
                                    )}
                                </div>
                            </div>
                        ))}

                        {chatLoading && (
                            <div className="flex justify-start">
                                <div className="bg-slate-100 rounded-2xl px-4 py-3 flex items-center gap-2">
                                    <Loader className="w-4 h-4 animate-spin text-slate-500" />
                                    <span className="text-slate-500 text-sm">Thinking...</span>
                                </div>
                            </div>
                        )}
                        <div ref={chatEndRef} />
                    </div>

                    {chatToken && (
                        <div className="px-6 py-4 border-t border-slate-200">
                            <div className="flex gap-3">
                                <input
                                    type="text"
                                    value={chatInput}
                                    onChange={(e) => setChatInput(e.target.value)}
                                    onKeyDown={handleChatKeyDown}
                                    placeholder="Ask a question about your data..."
                                    className="flex-1 px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                    disabled={chatLoading}
                                />
                                <Button 
                                    onClick={handleSendMessage} 
                                    disabled={chatLoading || !chatInput.trim()}
                                    className="px-4"
                                >
                                    <Send className="w-4 h-4" />
                                </Button>
                            </div>
                        </div>
                    )}
                </div>
                )}
                
            </div>
            
        </div>
    );
};

export default ProjectDetailView;
