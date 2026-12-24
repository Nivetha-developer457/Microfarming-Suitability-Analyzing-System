import { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import { api } from '../lib/api';

interface User {
  id?: string;
  email: string;
  username: string;
  isAdmin?: boolean;
}

interface AuthContextType {
  user: User | null;
  profile: { username: string } | null;
  loading: boolean;
  signUp: (email: string, password: string, username: string) => Promise<{ error: Error | null }>;
  signIn: (email: string, password: string) => Promise<{ error: Error | null; isAdmin?: boolean }>;
  signOut: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [profile, setProfile] = useState<{ username: string } | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const checkAuth = async () => {
      const token = localStorage.getItem('auth_token');
      const savedUser = localStorage.getItem('user_data');

      if (token && savedUser) {
        try {
          const parsedUser = JSON.parse(savedUser);
          setUser(parsedUser);
          setProfile({ username: parsedUser.username });
        } catch (e) {
          localStorage.removeItem('auth_token');
          localStorage.removeItem('user_data');
        }
      }
      setLoading(false);
    };

    checkAuth();
  }, []);

  const signUp = async (email: string, password: string, username: string) => {
    try {
      await api.register(email, username, password);
      return { error: null };
    } catch (error: any) {
      return { error };
    }
  };

  const signIn = async (email: string, password: string) => {
    try {
      const data = await api.login(email, password);
      const userData = { email, username: data.username, isAdmin: data.isAdmin };
      setUser(userData);
      setProfile({ username: data.username });
      localStorage.setItem('user_data', JSON.stringify(userData));
      return { error: null, isAdmin: data.isAdmin };
    } catch (error: any) {
      return { error };
    }
  };

  const signOut = async () => {
    // Clear auth tokens
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user_data');
    // Clear session-scoped data (space analysis, preferences cache, health data)
    localStorage.removeItem('last_space_analysis');
    localStorage.removeItem('space_analysis_pending');
    localStorage.removeItem('user_preferences');
    localStorage.removeItem('latestAnalysis');
    localStorage.removeItem('returnToView');
    setUser(null);
    setProfile(null);
  };

  return (
    <AuthContext.Provider value={{ user, profile, loading, signUp, signIn, signOut }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
