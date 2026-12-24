import { useState } from 'react';
import { UserManager } from './UserManager';
import { LayoutDashboard, LogOut, Sprout, Users } from 'lucide-react';

interface AdminDashboardProps {
  onLogout: () => void;
}

export function AdminDashboard({ onLogout }: AdminDashboardProps) {
  const [activeTab, setActiveTab] = useState<'users'>('users');

  return (
    <div className="min-h-screen bg-gray-100 flex">
      {/* Sidebar */}
      <aside className="w-64 bg-gray-900 text-white flex-shrink-0">
        <div className="p-6 flex items-center gap-2 border-b border-gray-800">
           <LayoutDashboard className="text-green-500" />
           <span className="font-bold text-lg">Admin Panel</span>
        </div>
        <nav className="p-4 space-y-2">
          <button 
            onClick={() => setActiveTab('users')}
            className={`w-full flex items-center gap-3 px-4 py-3 rounded-md transition-colors bg-gray-800 text-white`}
          >
            <Users size={20} /> Users
          </button>
        </nav>
        <div className="absolute bottom-0 w-64 p-4 border-t border-gray-800">
          <button 
            onClick={onLogout}
            className="w-full flex items-center gap-2 text-red-400 hover:text-red-300 px-4 py-2"
          >
             <LogOut size={20} /> Logout
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-auto">
         <UserManager />
      </main>
    </div>
  );
}
