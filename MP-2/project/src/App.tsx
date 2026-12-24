import { useState, useEffect } from 'react';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { LoginForm } from './components/Auth/LoginForm';
import { RegisterForm } from './components/Auth/RegisterForm';
import { Dashboard } from './components/Dashboard/Dashboard';
import { AdminLogin } from './components/Admin/AdminLogin';
import { AdminDashboard } from './components/Admin/AdminDashboard';
import { Sprout } from 'lucide-react';

function AppContent() {
  const { user, loading, signOut } = useAuth();
  const [showLogin, setShowLogin] = useState(true);
  const [isAdminMode, setIsAdminMode] = useState(false);
  const [isAdminAuthenticated, setIsAdminAuthenticated] = useState(false);

  // Check URL for admin access
  useEffect(() => {
    if (window.location.hash === '#admin') {
       setIsAdminMode(true);
    }
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50 flex items-center justify-center">
        <div className="text-center">
          <Sprout className="w-16 h-16 text-green-600 animate-pulse mx-auto mb-4" />
          <p className="text-gray-700">Loading...</p>
        </div>
      </div>
    );
  }

  // Admin View
  if (isAdminMode) {
     if (isAdminAuthenticated) {
        return <AdminDashboard onLogout={() => {setIsAdminAuthenticated(false); setIsAdminMode(false); window.location.hash='';}} />;
     }
     return (
       <div className="min-h-screen bg-gray-100 flex items-center justify-center">
          <AdminLogin 
            onLogin={() => setIsAdminAuthenticated(true)} 
            onBack={() => {setIsAdminMode(false); window.location.hash='';}} 
          />
       </div>
     );
  }

  // User View
  if (user) {
    if (user.isAdmin) {
      return <AdminDashboard onLogout={() => signOut()} />;
    }
    return <Dashboard />;
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50 flex items-center justify-center p-4">
      <div className="w-full max-w-6xl">
        <div className="text-center mb-8">
          <div className="flex items-center justify-center mb-4">
            <Sprout className="w-12 h-12 text-green-600 mr-3" />
            <h1 className="text-4xl font-bold text-gray-800">Plant Recommendation System</h1>
          </div>
          <p className="text-gray-600 max-w-2xl mx-auto">
            Get intelligent plant recommendations based on your space, location, and preferences.
            Upload images for space analysis and plant health detection.
          </p>
        </div>

        <div className="flex justify-center">
          {showLogin ? (
            <LoginForm 
              onSwitchToRegister={() => setShowLogin(false)} 
              onAdminLogin={() => {
                setIsAdminMode(true);
                setIsAdminAuthenticated(true);
              }}
            />
          ) : (
            <RegisterForm onSwitchToLogin={() => setShowLogin(true)} />
          )}
        </div>
      </div>
    </div>
  );
}

function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}

export default App;
