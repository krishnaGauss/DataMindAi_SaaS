import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './hooks/useAuth';
import { LoginPage } from './components/auth/LoginPage';
import { ChatApp } from './components/chat/ChatApp';
import PlaygroundPage from './pages/PlaygroundPage';
import ProjectDetailView from './pages/ProjectDetailView';
import LandingPage from './pages/LandingPage';
const App = () => {
  const { isLoggedIn, token, login, logout } = useAuth();

  return (
    <div className="font-sans antialiased">
      <Routes>
        <Route
          path="/login"
          element={isLoggedIn ? <Navigate to="/chat" /> : <LoginPage onLogin={login} />}
        />
        <Route
          path="/chat"
          element={isLoggedIn ? <ChatApp token={token} onLogout={logout} /> : <Navigate to="/login" />}
        />
        <Route
          path="/playground"
          element={isLoggedIn ? <PlaygroundPage /> : <Navigate to="/login" />}
        />
        <Route
          path="/playground/project/:projectId"
          element={isLoggedIn ? <ProjectDetailView /> : <Navigate to="/login" />}
        />
        <Route path="*" element={<LandingPage />} />
      </Routes>
    </div>
  );
};

export default App;