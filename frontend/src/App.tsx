import React from 'react';
import Dashboard from './pages/Dashboard';

function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Simple Header for Demo */}
      <header className="bg-white shadow-sm border-b border-gray-200 h-16 fixed top-0 left-0 right-0 z-40">
        <div className="flex items-center justify-between px-6 h-full">
          <div className="flex items-center">
            <h1 className="text-xl font-semibold text-gray-900">OMR Evaluation System - Demo</h1>
          </div>
        </div>
      </header>
      
      {/* Main Content */}
      <main className="pt-16 p-6">
        <div className="max-w-7xl mx-auto">
          <Dashboard />
        </div>
      </main>
    </div>
  );
}

export default App;
