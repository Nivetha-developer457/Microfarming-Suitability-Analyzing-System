import { useEffect, useState } from 'react';
import Modal from 'react-modal';
import { api } from '../../lib/api';
import { User, Mail, Calendar, ShieldCheck, ShieldAlert } from 'lucide-react';

interface UserRecord {
  id: string | number;
  username: string;
  email: string;
  isAdmin: boolean;
  createdAt: string;
  sessionCount?: number;
  sessions?: SessionRecord[];
  totalUsageSeconds?: number;
}

interface SessionRecord {
  login: string | null;
  logout: string | null;
  duration_seconds: number | null;
}

export function UserManager() {
  const [users, setUsers] = useState<UserRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selectedUser, setSelectedUser] = useState<UserRecord | null>(null);
  const [sessionModalOpen, setSessionModalOpen] = useState(false);

  useEffect(() => {
    fetchUsers();
  }, []);

  const fetchUsers = async () => {
    try {
      setLoading(true);
      // Fetch user sessions for all users
      const data = await api.getAdminUserSessions();
      setUsers(data);
    } catch (err: any) {
      setError(err.message || 'Failed to load users');
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="p-8 text-center text-gray-500">Loading users...</div>;

  return (
    <div className="p-8">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold flex items-center gap-2">
          <User className="text-blue-600" />
          Registered Users
        </h2>
        <div className="bg-blue-100 text-blue-800 px-4 py-2 rounded-full font-medium">
          Total: {users.length}
        </div>
      </div>

      {error && (
        <div className="bg-red-50 text-red-600 p-4 rounded-lg mb-6 flex items-center gap-2">
          <ShieldAlert size={20} />
          {error}
        </div>
      )}

      <div className="bg-white rounded-lg shadow overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Username</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Email</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Role</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Joined</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Sessions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {users.map((user) => (
              <tr key={user.id} className="hover:bg-gray-50 cursor-pointer" onClick={() => { setSelectedUser(user); setSessionModalOpen(true); }}>
                <td className="px-6 py-4 whitespace-nowrap font-medium text-gray-900">{user.username}</td>
                <td className="px-6 py-4 whitespace-nowrap text-gray-500">
                  <div className="flex items-center gap-2">
                    <Mail size={16} /> {user.email}
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  {user.isAdmin ? (
                    <span className="flex items-center gap-1 text-purple-700 bg-purple-100 px-2 py-1 rounded-full text-xs font-semibold w-fit">
                      <ShieldCheck size={14} /> Admin
                    </span>
                  ) : (
                    <span className="flex items-center gap-1 text-green-700 bg-green-100 px-2 py-1 rounded-full text-xs font-semibold w-fit">
                      <User size={14} /> User
                    </span>
                  )}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-gray-500">
                  <div className="flex items-center gap-2">
                    <Calendar size={16} />
                    {new Date(user.createdAt).toLocaleDateString()}
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-blue-600 underline">
                  {user.sessionCount ?? 0}
                </td>
              </tr>
            ))}
            {users.length === 0 && !error && (
              <tr>
                <td colSpan={5} className="px-6 py-8 text-center text-gray-500">
                  No users registered yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {/* Session Modal */}
      <Modal
        isOpen={sessionModalOpen}
        onRequestClose={() => setSessionModalOpen(false)}
        contentLabel="User Sessions"
        ariaHideApp={false}
        style={{ content: { maxWidth: 600, margin: 'auto', borderRadius: 12 } }}
      >
        <button className="float-right text-gray-500 hover:text-gray-800" onClick={() => setSessionModalOpen(false)}>&times;</button>
        <h3 className="text-xl font-bold mb-2">Session Details for {selectedUser?.username}</h3>
        <div className="mb-2 text-gray-600">Total Sessions: {selectedUser?.sessionCount ?? 0}</div>
        <div className="mb-2 text-gray-600">Total Usage: {selectedUser?.totalUsageSeconds ? (selectedUser.totalUsageSeconds/3600).toFixed(2) : 0} hours</div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr>
                <th className="px-2 py-1">Login Time</th>
                <th className="px-2 py-1">Logout Time</th>
                <th className="px-2 py-1">Duration (min)</th>
              </tr>
            </thead>
            <tbody>
              {selectedUser?.sessions?.map((s, idx) => (
                <tr key={idx}>
                  <td className="px-2 py-1">{s.login ? new Date(s.login).toLocaleString() : '-'}</td>
                  <td className="px-2 py-1">{s.logout ? new Date(s.logout).toLocaleString() : '-'}</td>
                  <td className="px-2 py-1">{s.duration_seconds ? (s.duration_seconds/60).toFixed(1) : '-'}</td>
                </tr>
              ))}
              {(!selectedUser?.sessions || selectedUser.sessions.length === 0) && (
                <tr><td colSpan={3} className="text-center text-gray-400">No sessions found.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </Modal>
    </div>
  );
}


