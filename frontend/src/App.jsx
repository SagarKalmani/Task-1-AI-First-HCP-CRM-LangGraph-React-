import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import LogInteractionScreen from './pages/LogInteractionScreen';
import './App.css'; 

function App() {
  const [isDarkMode, setIsDarkMode] = useState(false);

  const toggleTheme = () => {
    setIsDarkMode(!isDarkMode);
    if (!isDarkMode) {
      document.body.classList.add('dark-theme');
    } else {
      document.body.classList.remove('dark-theme');
    }
  };

  return (
    <Router>
      <div className={`app-container ${isDarkMode ? 'dark-theme' : ''}`} style={{ gridTemplateColumns: '1fr' }}>
        {/* <Sidebar /> */}
        <div className="main-content" style={{ padding: 0 }}>
          {/* <Header isDarkMode={isDarkMode} toggleTheme={toggleTheme} /> */}
          <main className="page-content" style={{ padding: '20px' }}>
            <Routes>
              <Route path="/" element={<Navigate to="/log-interaction" replace />} />
              <Route path="/log-interaction" element={<LogInteractionScreen />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </main>
        </div>
      </div>
    </Router>
  );
}

export default App;
