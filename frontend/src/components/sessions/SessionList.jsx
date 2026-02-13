import React, { useState, useEffect } from 'react';
import { Search } from 'lucide-react';
import ContextMenu from './ContextMenu';

const SessionList = ({ sessions, currentSessionId, onSelectSession, onDeleteSession }) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [contextMenu, setContextMenu] = useState(null);

  const filteredSessions = Object.values(sessions)
    .filter(session => 
      (session.title || '').toLowerCase().includes(searchQuery.toLowerCase()) || 
      session.messages?.some(msg => (msg.content || '').toLowerCase().includes(searchQuery.toLowerCase()))
    )
    .sort((a, b) => new Date(b.lastActivity) - new Date(a.lastActivity));

  useEffect(() => {
    const handleClickOutside = () => setContextMenu(null);
    window.addEventListener('click', handleClickOutside);
    return () => window.removeEventListener('click', handleClickOutside);
  }, []);

  const handleContextMenu = (e, session) => {
    e.preventDefault();
    setContextMenu({ x: e.clientX, y: e.clientY, session });
  };

  const handleDelete = () => {
    if (contextMenu && contextMenu.session) {
      onDeleteSession(contextMenu.session.id);
      setContextMenu(null);
    }
  };

  return (
    <>
      <div className="relative mb-4">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
        <input 
          type="text"
          placeholder="Search chat history..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
      </div>

      <div className="flex-1 overflow-y-auto px-2">
        {filteredSessions.length > 0 ? (
          filteredSessions
            .filter(session => session && session.id)
            .map((session, index) => (
              <div 
                key={session.id || `session-${index}`} 
                onClick={() => onSelectSession(session.id)}
                onContextMenu={(e) => handleContextMenu(e, session)}
                className={`p-3 rounded-lg cursor-pointer transition-colors mb-2 ${
                  currentSessionId === session.id 
                    ? 'bg-blue-100 text-blue-800' 
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                <h4 className="font-medium text-sm truncate">{session.title || 'Untitled Session'}</h4>
                <p className="text-xs text-gray-500">
                  {new Date(session.lastActivity).toLocaleString()}
                </p>
              </div>
            ))
        ) : (
          <p className="text-center text-gray-400 text-sm mt-4">No sessions found.</p>
        )}
      </div>

      {contextMenu && (
        <ContextMenu 
          x={contextMenu.x}
          y={contextMenu.y}
          onClose={() => setContextMenu(null)}
          onDelete={handleDelete}
        />
      )}
    </>
  );
};

export default SessionList