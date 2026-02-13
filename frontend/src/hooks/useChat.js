import { useState, useCallback, useEffect } from 'react';
import { ChatService } from '../services/chatService';

export const useChat = (token) => {
  const [sessions, setSessions] = useState({});
  const [currentSessionId, setCurrentSessionId] = useState(null);
  const [systemStatus, setSystemStatus] = useState({ has_documents: false, document_count: 0 });
  const [isLoading, setIsLoading] = useState(false);

  const checkSystemStatus = useCallback(async () => {
    try {
      const status = await ChatService.getStatus();
      setSystemStatus(status);
    } catch (error) {
      console.error('Error checking system status:', error);
    }
  }, []);

  const fetchChatHistory = useCallback(async () => {
    try {
      const data = await ChatService.fetchHistory(token);
      if (!data || !data.sessions) {
        console.log('No sessions data received from backend');
        setSessions({});
        return;
      }
      const sessionsWithIds = Object.entries(data.sessions).reduce((acc, [id, session]) => {
        if (session && id) {
          acc[id] = { ...session, id };
        } else {
          console.warn('Skipping invalid session:', { id, session });
        }
        return acc;
      }, {});
      
      console.log(`Loaded ${Object.keys(sessionsWithIds).length} sessions from backend`);
      setSessions(sessionsWithIds);
      
      const sessionIds = Object.keys(sessionsWithIds);
      if (sessionIds.length > 0) {
        const sortedSessions = sessionIds.sort((a, b) => 
          new Date(sessionsWithIds[b].lastActivity) - new Date(sessionsWithIds[a].lastActivity)
        );
        setCurrentSessionId(sortedSessions[0]);
      } else {
        console.log('No valid sessions found, backend should have created one');
      }
    } catch (error) {
      console.error('Failed to fetch chat history:', error);
      setSessions({});
    }
  }, [token]);

  const createNewSession = useCallback(async () => {
    setIsLoading(true);
    try {
      const data = await ChatService.createSession(token);
      const newSession = data.session;
      setSessions(prev => ({
        ...prev,
        [newSession.id]: { ...newSession, messages: [] }
      }));
      setCurrentSessionId(newSession.id);
    } catch (error) {
      console.error('Error creating new session:', error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, [token]);

  const deleteSession = useCallback(async (sessionId) => {
    try {
      await ChatService.deleteSession(sessionId, token);
      setSessions(prev => {
        const newSessions = { ...prev };
        delete newSessions[sessionId];
        return newSessions;
      });

      if (currentSessionId === sessionId) {
        const remainingSessions = Object.keys(sessions).filter(id => id !== sessionId);
        if (remainingSessions.length > 0) {
          const sortedSessions = remainingSessions.sort((a, b) => 
            new Date(sessions[b].lastActivity) - new Date(sessions[a].lastActivity)
          );
          setCurrentSessionId(sortedSessions[0]);
        } else {
          createNewSession();
        }
      }
    } catch (error) {
      console.error('Failed to delete session:', error);
    }
  }, [token, currentSessionId, sessions, createNewSession]);

  useEffect(() => {
    if (token) {
      fetchChatHistory();
      checkSystemStatus();
    }
  }, [token, fetchChatHistory, checkSystemStatus]);

  return {
    sessions,
    setSessions,
    currentSessionId,
    setCurrentSessionId,
    systemStatus,
    isLoading,
    checkSystemStatus,
    createNewSession,
    deleteSession
  };
};