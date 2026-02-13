import React, { useState, useEffect } from 'react';
import { Building2, Key, Copy, Check, AlertTriangle, Plus, RefreshCw, X, Shield, Loader } from 'lucide-react';
import { Button } from '../components/common/Button';
import { useAuth } from '../hooks/useAuth';
import { useNavigate } from 'react-router-dom';
import { playgroundService } from '../services/playgroundService';
import { jwtDecode } from "jwt-decode";

const PlaygroundPage = () => {
  const { token, logout } = useAuth();
  const navigate = useNavigate();

  const [loading, setLoading] = useState(true);
  const [registrationStatus, setRegistrationStatus] = useState('UNREGISTERED'); // 'UNREGISTERED' | 'REGISTERED'
  const [credentials, setCredentials] = useState({ clientId: '', clientSecret: '' });
  const [showCredentialsModal, setShowCredentialsModal] = useState(false);
  const [showProjectIdModal, setShowProjectIdModal] = useState(false);
  const [showRegenerateModal, setShowRegenerateModal] = useState(false);
  const [projects, setProjects] = useState([]);
  const [copiedText, setCopiedText] = useState('');
  const [error, setError] = useState('');

  const [orgName, setOrgName] = useState('');
  const [email, setEmail] = useState('');
  const [projectName, setProjectName] = useState('');
  const [newProjectId, setNewProjectId] = useState('');
  const [newSecret, setNewSecret] = useState('');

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
  useEffect(() => {
    const checkStatus = async () => {
        if (!userId) {
            setLoading(false);
            return;
        }

        try {
            const storedClientId = sessionStorage.getItem('playground_client_id');
            const storedClientSecret = sessionStorage.getItem('playground_client_secret');
            
            if (storedClientId && storedClientSecret) {
                setCredentials({ clientId: storedClientId, clientSecret: storedClientSecret });
                setRegistrationStatus('REGISTERED');
                setLoading(false);
                return;
            }

            const status = await playgroundService.checkRegistrationStatus(userId);
            
            if (status.registered) {
                setCredentials(prev => ({ ...prev, clientId: status.client_id }));
                setRegistrationStatus('REGISTERED');
            } else {
                setRegistrationStatus('UNREGISTERED');
                
                setCredentials({ clientId: '', clientSecret: '' });
                sessionStorage.removeItem('playground_client_id');
                sessionStorage.removeItem('playground_client_secret');
            }
        } catch (err) {
            console.error("Organization status check failed:", err);
            setRegistrationStatus('UNREGISTERED');
        } finally {
            setLoading(false);
        }
    };

    checkStatus();
  }, [userId]);

  useEffect(() => {
    if (registrationStatus === 'REGISTERED') {
      loadProjects();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [registrationStatus, credentials.clientId, credentials.clientSecret]);

  const loadProjects = async () => {
    try {
      if (credentials.clientId && credentials.clientSecret) {
        const data = await playgroundService.listProjects(credentials.clientId, credentials.clientSecret);
        setProjects(data.projects);
      } else if (userId) {
        const data = await playgroundService.listUserProjects(userId);
        setProjects(data.projects);
      }
    } catch (err) {
      console.error(err);
      setError(err.message);
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      if (!userId) throw new Error("User ID not found. Please log in again.");
      
      const data = await playgroundService.registerOrganization(orgName, email, userId);
      
      const newCredentials = {
        clientId: data.client_id,
        clientSecret: data.client_secret,
      };
      
      setCredentials(newCredentials);
      sessionStorage.setItem('playground_client_id', data.client_id);
      sessionStorage.setItem('playground_client_secret', data.client_secret);
      
      setShowCredentialsModal(true);
      setRegistrationStatus('REGISTERED');
      
      setOrgName('');
      setEmail('');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateProject = async (e) => {
    e.preventDefault();
    if (!credentials.clientSecret) {
        setError("Missing Client Secret. Please regenerate your secret to perform this action.");
        return;
    }
    setError('');
    setLoading(true);

    try {
      const response = await playgroundService.createProject(
        projectName,
        credentials.clientId,
        credentials.clientSecret
      );
      
      setNewProjectId(response.project_id);
      setShowProjectIdModal(true);
      setProjectName('');
      
      await loadProjects();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleRevokeProject = async (projectId) => {
    if (!credentials.clientSecret) {
        setError("Missing Client Secret. Please regenerate your secret to perform this action.");
        return;
    }
    if (!window.confirm('Are you sure you want to revoke this project? This action cannot be undone.')) {
      return;
    }

    setLoading(true);
    try {
      await playgroundService.revokeProject(projectId, credentials.clientId, credentials.clientSecret);
      await loadProjects();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleRegenerateSecret = async () => {
    setError('');
    setLoading(true);

    try {
      let response;
      if (credentials.clientSecret) {
          response = await playgroundService.regenerateSecret(
            credentials.clientId,
            credentials.clientSecret
          );
      } else {
          response = await playgroundService.regenerateSecretByUser(userId);
      }
      
      const newCredentials = {
        clientId: response.client_id,
        clientSecret: response.client_secret,
      };
      
      setCredentials(newCredentials);
      sessionStorage.setItem('playground_client_id', response.client_id);
      sessionStorage.setItem('playground_client_secret', response.client_secret);
      
      setNewSecret(response.client_secret);
      setShowRegenerateModal(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = (text, label) => {
    navigator.clipboard.writeText(text);
    setCopiedText(label);
    setTimeout(() => setCopiedText(''), 2000);
  };

  const maskClientId = (id) => {
    if (id.length <= 12) return id;
    return id.substring(0, 12) + '...';
  };

  return (
    <div className="min-h-screen bg-slate-50">
      <div className="bg-white border-b border-slate-200 px-6 py-4 flex justify-between items-center">
        <h1 className="text-xl font-bold text-slate-800 flex items-center gap-2">
          <Shield className="w-6 h-6 text-blue-600" />
          Enterprise Playground
        </h1>
        <div className="flex gap-3">
          <Button onClick={() => navigate('/chat')} variant="secondary">Back to Chat</Button>
          <Button onClick={logout} variant="danger">Logout</Button>
        </div>
      </div>

      {error && (
        <div className="max-w-6xl mx-auto mt-6 px-6">
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg flex items-center gap-2">
            <AlertTriangle className="w-5 h-5" />
            <span>{error}</span>
            <button onClick={() => setError('')} className="ml-auto">
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}

      <div className="max-w-6xl mx-auto p-6">
        {registrationStatus === 'UNREGISTERED' ? (
          <div className="max-w-md mx-auto mt-12">
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-8">
              <div className="text-center mb-6">
                <div className="inline-flex items-center justify-center w-16 h-16 bg-blue-100 rounded-full mb-4">
                  <Building2 className="w-8 h-8 text-blue-600" />
                </div>
                <h2 className="text-2xl font-bold text-slate-800 mb-2">Get Started</h2>
                <p className="text-slate-600">Register your organization to access the RAG plugin</p>
              </div>

              <form onSubmit={handleRegister} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">
                    Organization Name
                  </label>
                  <input
                    type="text"
                    value={orgName}
                    onChange={(e) => setOrgName(e.target.value)}
                    required
                    className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    placeholder="Acme Corporation"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">
                    Email Address
                  </label>
                  <input
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                    className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    placeholder="admin@acme.com"
                  />
                </div>

                <Button
                  type="submit"
                  disabled={loading}
                  className="w-full flex items-center justify-center gap-2"
                >
                  {loading ? (
                    <>
                      <Loader className="w-4 h-4 animate-spin" />
                      Registering...
                    </>
                  ) : (
                    <>
                      <Building2 className="w-4 h-4" />
                      Register Organization
                    </>
                  )}
                </Button>
              </form>
            </div>
          </div>
        ) : (
          <div className="space-y-6">
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h2 className="text-lg font-semibold text-slate-800 flex items-center gap-2">
                    <Key className="w-5 h-5 text-slate-600" />
                    Your Credentials
                  </h2>
                  <p className="text-sm text-slate-600 mt-1">Use these credentials to authenticate API requests</p>
                </div>
                <button
                  onClick={handleRegenerateSecret}
                  disabled={loading}
                  className="flex items-center gap-2 px-4 py-2 text-sm bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-lg transition-colors disabled:opacity-50"
                >
                  <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
                  Regenerate Secret
                </button>
              </div>

              {!credentials.clientSecret && (
                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4 flex items-start gap-2">
                    <Shield className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
                    <div>
                        <p className="text-sm text-blue-800 font-medium">View Only Mode</p>
                        <p className="text-sm text-blue-600 mt-1">
                            Your client secret is not available. You can view your projects, but to Create or Revoke projects, you must <strong>Regenerate your Secret</strong> (which will invalidate the old one).
                        </p>
                    </div>
                  </div>
              )}

              <div className="space-y-3">
                <div>
                  <label className="block text-xs font-medium text-slate-500 mb-1">Client ID</label>
                  <div className="flex items-center gap-2 bg-slate-50 border border-slate-200 rounded-lg p-3">
                    <code className="flex-1 text-sm font-mono text-slate-800">{maskClientId(credentials.clientId)}</code>
                    <button
                      onClick={() => copyToClipboard(credentials.clientId, 'clientId')}
                      className="p-1 hover:bg-slate-200 rounded transition-colors"
                    >
                      {copiedText === 'clientId' ? (
                        <Check className="w-4 h-4 text-green-600" />
                      ) : (
                        <Copy className="w-4 h-4 text-slate-600" />
                      )}
                    </button>
                  </div>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
              <h2 className="text-lg font-semibold text-slate-800 mb-4 flex items-center gap-2">
                <Plus className="w-5 h-5 text-blue-600" />
                Create New Project
              </h2>

              <form onSubmit={handleCreateProject} className="flex gap-3">
                <input
                  type="text"
                  value={projectName}
                  onChange={(e) => setProjectName(e.target.value)}
                  required
                  placeholder="Enter project name"
                  className="flex-1 px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                />
                <Button type="submit" disabled={loading} className="flex items-center gap-2">
                  {loading ? (
                    <Loader className="w-4 h-4 animate-spin" />
                  ) : (
                    <Plus className="w-4 h-4" />
                  )}
                  Create Project
                </Button>
              </form>
            </div>

            <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
              <h2 className="text-lg font-semibold text-slate-800 mb-4">Your Projects</h2>

              {projects.length === 0 ? (
                <div className="text-center py-12 text-slate-500">
                  <Building2 className="w-12 h-12 mx-auto mb-3 text-slate-300" />
                  <p>No projects yet. Create your first project above.</p>
                </div>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b border-slate-200">
                        <th className="text-left py-3 px-4 text-sm font-semibold text-slate-700">Project Name</th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-slate-700">Project ID</th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-slate-700">Status</th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-slate-700">Created</th>
                        <th className="text-right py-3 px-4 text-sm font-semibold text-slate-700">Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      {projects.map((project) => (
                        <tr 
                            key={project.project_id_full} 
                            className="border-b border-slate-100 hover:bg-slate-50 cursor-pointer"
                            onClick={() => navigate(`/playground/project/${project.project_id_full}`, { state: { project } })}
                        >
                          <td className="py-3 px-4 text-sm text-slate-800 font-medium">{project.name}</td>
                          <td className="py-3 px-4" onClick={(e) => e.stopPropagation()}>
                            <div className="flex items-center gap-2">
                              <code className="text-xs font-mono text-slate-600 bg-slate-100 px-2 py-1 rounded">
                                {project.project_id_masked}
                              </code>
                              <button
                                onClick={() => copyToClipboard(project.project_id_full, project.project_id_full)}
                                className="p-1 hover:bg-slate-200 rounded transition-colors"
                              >
                                {copiedText === project.project_id_full ? (
                                  <Check className="w-3 h-3 text-green-600" />
                                ) : (
                                  <Copy className="w-3 h-3 text-slate-500" />
                                )}
                              </button>
                            </div>
                          </td>
                          <td className="py-3 px-4">
                            <span
                              className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                                project.is_active
                                  ? 'bg-green-100 text-green-800'
                                  : 'bg-red-100 text-red-800'
                              }`}
                            >
                              {project.status}
                            </span>
                          </td>
                          <td className="py-3 px-4 text-sm text-slate-600">
                            {new Date(project.created_at).toLocaleDateString()}
                          </td>
                          <td className="py-3 px-4 text-right">
                            {project.is_active && (
                              <button
                                onClick={() => handleRevokeProject(project.project_id_full)}
                                disabled={loading}
                                className="text-sm text-red-600 hover:text-red-700 font-medium disabled:opacity-50"
                              >
                                Revoke
                              </button>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      {showCredentialsModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-xl shadow-xl max-w-lg w-full p-6">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center">
                <Check className="w-6 h-6 text-green-600" />
              </div>
              <div>
                <h3 className="text-xl font-bold text-slate-800">Registration Successful!</h3>
                <p className="text-sm text-slate-600">Your enterprise credentials</p>
              </div>
            </div>

            <div className="bg-amber-50 border border-amber-200 rounded-lg p-4 mb-4 flex items-start gap-2">
              <AlertTriangle className="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" />
              <p className="text-sm text-amber-800">
                <strong>Important:</strong> Store these credentials safely. The secret will not be shown again.
              </p>
            </div>

            <div className="space-y-3 mb-6">
              <div>
                <label className="block text-xs font-medium text-slate-500 mb-1">Client ID</label>
                <div className="flex items-center gap-2 bg-slate-50 border border-slate-200 rounded-lg p-3">
                  <code className="flex-1 text-sm font-mono text-slate-800 break-all">{credentials.clientId}</code>
                  <button
                    onClick={() => copyToClipboard(credentials.clientId, 'modalClientId')}
                    className="p-1 hover:bg-slate-200 rounded transition-colors flex-shrink-0"
                  >
                    {copiedText === 'modalClientId' ? (
                      <Check className="w-4 h-4 text-green-600" />
                    ) : (
                      <Copy className="w-4 h-4 text-slate-600" />
                    )}
                  </button>
                </div>
              </div>

              <div>
                <label className="block text-xs font-medium text-slate-500 mb-1">Client Secret</label>
                <div className="flex items-center gap-2 bg-slate-50 border border-slate-200 rounded-lg p-3">
                  <code className="flex-1 text-sm font-mono text-slate-800 break-all">{credentials.clientSecret}</code>
                  <button
                    onClick={() => copyToClipboard(credentials.clientSecret, 'modalClientSecret')}
                    className="p-1 hover:bg-slate-200 rounded transition-colors flex-shrink-0"
                  >
                    {copiedText === 'modalClientSecret' ? (
                      <Check className="w-4 h-4 text-green-600" />
                    ) : (
                      <Copy className="w-4 h-4 text-slate-600" />
                    )}
                  </button>
                </div>
              </div>
            </div>

            <Button onClick={() => setShowCredentialsModal(false)} className="w-full">
              I've Saved My Credentials
            </Button>
          </div>
        </div>
      )}

      {showProjectIdModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-xl shadow-xl max-w-lg w-full p-6">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
                <Check className="w-6 h-6 text-blue-600" />
              </div>
              <div>
                <h3 className="text-xl font-bold text-slate-800">Project Created!</h3>
                <p className="text-sm text-slate-600">Your project ID</p>
              </div>
            </div>

            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
              <p className="text-sm text-blue-800">
                Store this Project ID safely. You'll need it to configure your plugin.
              </p>
            </div>

            <div className="mb-6">
              <label className="block text-xs font-medium text-slate-500 mb-1">Project ID</label>
              <div className="flex items-center gap-2 bg-slate-50 border border-slate-200 rounded-lg p-3">
                <code className="flex-1 text-sm font-mono text-slate-800 break-all">{newProjectId}</code>
                <button
                  onClick={() => copyToClipboard(newProjectId, 'modalProjectId')}
                  className="p-1 hover:bg-slate-200 rounded transition-colors flex-shrink-0"
                >
                  {copiedText === 'modalProjectId' ? (
                    <Check className="w-4 h-4 text-green-600" />
                  ) : (
                    <Copy className="w-4 h-4 text-slate-600" />
                  )}
                </button>
              </div>
            </div>

            <Button onClick={() => setShowProjectIdModal(false)} className="w-full">
              Done
            </Button>
          </div>
        </div>
      )}

      {showRegenerateModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-xl shadow-xl max-w-lg w-full p-6">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center">
                <RefreshCw className="w-6 h-6 text-green-600" />
              </div>
              <div>
                <h3 className="text-xl font-bold text-slate-800">Secret Regenerated!</h3>
                <p className="text-sm text-slate-600">Your new client secret</p>
              </div>
            </div>

            <div className="bg-amber-50 border border-amber-200 rounded-lg p-4 mb-4 flex items-start gap-2">
              <AlertTriangle className="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" />
              <p className="text-sm text-amber-800">
                <strong>Important:</strong> The old secret is now invalid. Update your applications with this new secret.
              </p>
            </div>

            <div className="mb-6">
              <label className="block text-xs font-medium text-slate-500 mb-1">New Client Secret</label>
              <div className="flex items-center gap-2 bg-slate-50 border border-slate-200 rounded-lg p-3">
                <code className="flex-1 text-sm font-mono text-slate-800 break-all">{newSecret}</code>
                <button
                  onClick={() => copyToClipboard(newSecret, 'modalNewSecret')}
                  className="p-1 hover:bg-slate-200 rounded transition-colors flex-shrink-0"
                >
                  {copiedText === 'modalNewSecret' ? (
                    <Check className="w-4 h-4 text-green-600" />
                  ) : (
                    <Copy className="w-4 h-4 text-slate-600" />
                  )}
                </button>
              </div>
            </div>

            <Button onClick={() => setShowRegenerateModal(false)} className="w-full">
              I've Saved My New Secret
            </Button>
          </div>
        </div>
      )}
    </div>
  );
};

export default PlaygroundPage;
