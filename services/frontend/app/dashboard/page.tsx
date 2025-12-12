'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { apiGet } from '@/lib/api-client';
import { clearToken, isAuthenticated } from '@/lib/auth';

interface User {
  id: number;
  telegram_id: number;
  created_at: string;
  last_login: string | null;
}

export default function DashboardPage() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push('/auth/telegram');
      return;
    }

    async function fetchUser() {
      try {
        const data = await apiGet<User>('/api/v1/me');
        setUser(data);
      } catch (error) {
        console.error('Failed to fetch user:', error);
      } finally {
        setLoading(false);
      }
    }

    fetchUser();
  }, [router]);

  const handleLogout = () => {
    clearToken();
    router.push('/auth/telegram');
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-xl">Loading...</div>
      </div>
    );
  }

  if (!user) {
    return null;
  }

  return (
    <div className="min-h-screen bg-gray-100 p-8">
      <div className="max-w-4xl mx-auto">
        <div className="bg-white rounded-lg shadow-md p-6">
          <div className="flex justify-between items-center mb-6">
            <h1 className="text-3xl font-bold">Dashboard</h1>
            <button
              onClick={handleLogout}
              className="px-4 py-2 bg-red-500 text-white rounded hover:bg-red-600"
            >
              Logout
            </button>
          </div>
          <div className="space-y-2">
            <p className="text-lg">Welcome, <span className="font-semibold">{user.telegram_id}</span></p>
            <p className="text-gray-600">User ID: {user.id}</p>
            <p className="text-gray-600">Created: {new Date(user.created_at).toLocaleString()}</p>
            {user.last_login && (
              <p className="text-gray-600">Last login: {new Date(user.last_login).toLocaleString()}</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
