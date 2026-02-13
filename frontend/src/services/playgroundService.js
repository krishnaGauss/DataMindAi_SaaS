import { API_BASE_URL } from '../utils/constants';

export const playgroundService = {
  
  async checkRegistrationStatus(userId) {
    const response = await fetch(`${API_BASE_URL}/plugin/status`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ user_id: userId }),
    });

    if (!response.ok) {
        // If 404/500, return non-registered response
        return { registered: false };
    }
    return await response.json();
  },

  
  async registerOrganization(orgName, email, userId) {
    const response = await fetch(`${API_BASE_URL}/plugin/org_register`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ 
        organization_name: orgName, 
        email,
        user_id: userId
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to register organization');
    }

    return await response.json();
  },

  
  async regenerateSecret(clientId, clientSecret) {
    const response = await fetch(`${API_BASE_URL}/plugin/regenerate_secret`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ client_id: clientId, client_secret: clientSecret }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to regenerate secret');
    }

    return await response.json();
  },

  
  async regenerateSecretByUser(userId) {
    const response = await fetch(`${API_BASE_URL}/plugin/regenerate_secret_by_user`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ user_id: userId }),
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to regenerate secret');
    }
    return await response.json();
  },

  
  async createProject(name, clientId, clientSecret) {
    const response = await fetch(`${API_BASE_URL}/plugin/projects`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Client-ID': clientId,
        'X-Client-Secret': clientSecret,
      },
      body: JSON.stringify({ name }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to create project');
    }

    return await response.json();
  },

  
  async listProjects(clientId, clientSecret) {
    const response = await fetch(`${API_BASE_URL}/plugin/projects`, {
      method: 'GET',
      headers: {
        'X-Client-ID': clientId,
        'X-Client-Secret': clientSecret,
      },
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to fetch projects');
    }

    return await response.json();
  },

  
  async listUserProjects(userId) {
    const response = await fetch(`${API_BASE_URL}/plugin/projects/by-user`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ user_id: userId }),
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to fetch projects');
    }
    return await response.json();
  },

  
  async revokeProject(projectId, clientId, clientSecret) {
    const response = await fetch(`${API_BASE_URL}/plugin/projects/${projectId}/revoke`, {
      method: 'PATCH',
      headers: {
        'X-Client-ID': clientId,
        'X-Client-Secret': clientSecret,
      },
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to revoke project');
    }

    return await response.json();
  },

  
  async ingestFiles(projectId, files, clientId, clientSecret) {
      const formData = new FormData();
      Array.from(files).forEach(file => {
          formData.append('files', file);
      });

      const response = await fetch(`${API_BASE_URL}/plugin/projects/${projectId}/ingest-files`, {
          method: 'POST',
          headers: {
              'X-Client-ID': clientId,
              'X-Client-Secret': clientSecret,
          },
          body: formData
      });

      if (!response.ok) {
          const error = await response.json();
          throw new Error(error.detail || 'Failed to ingest files');
      }
      return await response.json();
  },

 
  async ingestUrls(projectId, urls, clientId, clientSecret) {
      const response = await fetch(`${API_BASE_URL}/plugin/projects/${projectId}/ingest-urls`, {
          method: 'POST',
          headers: {
              'Content-Type': 'application/json',
              'X-Client-ID': clientId,
              'X-Client-Secret': clientSecret,
          },
          body: JSON.stringify({ urls })
      });

      if (!response.ok) {
          const error = await response.json();
          throw new Error(error.detail || 'Failed to ingest URLs');
      }
      return await response.json();
  },

  
  async getProjectDetails(projectId, clientId, clientSecret) {
      const response = await fetch(`${API_BASE_URL}/plugin/projects/${projectId}`, {
          method: 'GET',
          headers: {
              'X-Client-ID': clientId,
              'X-Client-Secret': clientSecret,
          }
      });

      if (!response.ok) {
          const error = await response.json();
          throw new Error(error.detail || 'Failed to fetch project details');
      }
      return await response.json();
  },

  
  async getProjectSourcesByUser(projectId, userId) {
      const response = await fetch(`${API_BASE_URL}/plugin/projects/sources-by-user`, {
          method: 'POST',
          headers: {
              'Content-Type': 'application/json',
          },
          body: JSON.stringify({ project_id: projectId, user_id: userId })
      });

      if (!response.ok) {
          const error = await response.json();
          throw new Error(error.detail || 'Failed to fetch project sources');
      }
      return await response.json();
  },

  
  async exchangeToken(clientId, clientSecret, projectId) {
      const response = await fetch(`${API_BASE_URL}/plugin/token`, {
          method: 'POST',
          headers: {
              'Content-Type': 'application/json',
          },
          body: JSON.stringify({
              client_id: clientId,
              client_secret: clientSecret,
              project_id: projectId
          })
      });

      if (!response.ok) {
          const error = await response.json();
          throw new Error(error.detail || 'Failed to exchange token');
      }
      return await response.json();
  },

  
  async sendPluginChatMessage(token, message) {
      const response = await fetch(`${API_BASE_URL}/plugin/chat`, {
          method: 'POST',
          headers: {
              'Content-Type': 'application/json',
              'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify({ message })
      });

      if (!response.ok) {
          if (response.status === 401) {
              throw new Error('Session expired. Please refresh the token.');
          }
          if (response.status === 403) {
              throw new Error('Access denied. Project may have been revoked.');
          }
          const error = await response.json();
          throw new Error(error.detail || 'Failed to send message');
      }
      return await response.json();
  }
};
