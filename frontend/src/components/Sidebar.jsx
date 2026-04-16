import React from 'react';
import { NavLink } from 'react-router-dom';
import { LayoutDashboard, Users, MessageSquareText, CalendarSync, Settings, LogOut } from 'lucide-react';
import './Sidebar.css';

const Sidebar = () => {
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="logo-container">
          <div className="logo-icon animate-spin" style={{animationDuration: '10s'}}>⚡</div>
          <h2>HCP<span className="text-accent">Connect</span></h2>
        </div>
      </div>
      
      <div className="sidebar-nav">
        <p className="nav-label">MAIN</p>
        <NavLink to="/dashboard" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
          <LayoutDashboard size={20} />
          <span>Dashboard</span>
        </NavLink>
        
        <NavLink to="/hcps" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
          <Users size={20} />
          <span>HCP Directory</span>
        </NavLink>
        
        <NavLink to="/log-interaction" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
          <MessageSquareText size={20} />
          <span>Log Interaction</span>
        </NavLink>
        
        <NavLink to="/history" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
          <CalendarSync size={20} />
          <span>History</span>
        </NavLink>
      </div>
      
      <div className="sidebar-footer">
        <button className="btn-sidebar">
          <Settings size={20} />
          <span>Settings</span>
        </button>
        <button className="btn-sidebar btn-logout">
          <LogOut size={20} />
          <span>Log Out</span>
        </button>
      </div>
    </aside>
  );
};

export default Sidebar;
