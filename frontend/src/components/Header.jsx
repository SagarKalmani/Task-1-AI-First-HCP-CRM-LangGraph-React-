import React from 'react';
import { Search, Bell, Moon, Sun } from 'lucide-react';
import './Header.css';

const Header = ({ isDarkMode, toggleTheme }) => {
  return (
    <header className="header glass-panel">
      <div className="header-search">
        <Search className="search-icon" size={18} />
        <input type="text" placeholder="Search HCPs, interactions, or resources..." className="search-input" />
      </div>
      
      <div className="header-actions">
        <button className="action-btn" onClick={toggleTheme} aria-label="Toggle Theme">
          {isDarkMode ? <Sun size={20} /> : <Moon size={20} />}
        </button>
        <button className="action-btn notification-btn">
          <Bell size={20} />
          <span className="badge">3</span>
        </button>
        
        <div className="user-profile">
          <div className="avatar">
            <img src="https://i.pravatar.cc/150?img=11" alt="Sales Rep" />
          </div>
          <div className="user-info">
            <span className="user-name">Alex Rep</span>
            <span className="user-role">Northeast Territory</span>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;
