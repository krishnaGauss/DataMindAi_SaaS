import React from 'react';
import { X, Plus, LogOut, Globe } from 'lucide-react';
import { Button } from '../common/Button';
import SessionList from '../sessions/SessionList';
import { useNavigate } from 'react-router-dom';

const Sidebar = ({ sessions, currentSessionId, onSelectSession, onNewChat, onLogout, isOpen, onClose, onDeleteSession }) => {
  const navigate = useNavigate();
  return (
    <>
      <div 
        className={`fixed inset-y-0 left-0 w-72 bg-white shadow-xl z-40 transform transition-transform duration-300 ease-in-out ${
          isOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex flex-col h-full p-4">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-bold text-gray-800">Chats</h2>
            <button onClick={onClose} className="p-2 rounded-lg text-gray-500 hover:bg-gray-100">
              <X className="w-5 h-5" />
            </button>
          </div>
          
          <Button onClick={onNewChat} className="w-full flex items-center justify-center gap-2 mb-4">
            <Plus className="w-4 h-4" />
            New Chat
          </Button>

          <Button 
            onClick={() => navigate('/playground')} 
            variant="secondary"
            className="w-full flex items-center justify-center gap-2 mb-4 bg-blue-50 text-blue-600 hover:bg-blue-100 border-blue-200"
          >
            <Globe className="w-4 h-4" />
            Playground
          </Button>
          
          <SessionList 
            sessions={sessions} 
            currentSessionId={currentSessionId} 
            onSelectSession={(id) => {
              onSelectSession(id);
              onClose();
            }} 
            onDeleteSession={onDeleteSession}
          />
          
          <div className="mt-auto pt-4 border-t border-gray-200">
            <Button onClick={onLogout} variant="danger" className="w-full flex items-center justify-center gap-2">
              <LogOut className="w-4 h-4" />
              Logout
            </Button>
          </div>
        </div>
      </div>
      
      {isOpen && (
        <div 
          onClick={onClose}
          className="fixed inset-0 bg-gray-900 bg-opacity-50 z-30 lg:hidden"
        />
      )}
    </>
  );
};

export default Sidebar;
