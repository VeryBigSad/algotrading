'use client';

import { useEffect, useRef } from 'react';
import { useRouter } from 'next/navigation';
import { storeToken } from '@/lib/auth';

interface TelegramUser {
  id: number;
  first_name: string;
  username?: string;
  photo_url?: string;
  auth_date: number;
  hash: string;
}

declare global {
  interface Window {
    onTelegramAuth?: (user: TelegramUser) => void;
  }
}

export default function TelegramAuthPage() {
  const router = useRouter();
  const scriptLoaded = useRef(false);

  useEffect(() => {
    window.onTelegramAuth = async (user: TelegramUser) => {
      try {
        const response = await fetch('http://localhost:8000/api/v1/auth/telegram/webhook', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(user),
        });

        if (!response.ok) {
          throw new Error('Authentication failed');
        }

        const data = await response.json();
        storeToken(data.access_token);
        router.push('/dashboard');
      } catch (error) {
        console.error('Auth error:', error);
        alert('Authentication failed');
      }
    };

    if (!scriptLoaded.current) {
      const script = document.createElement('script');
      script.src = 'https://telegram.org/js/telegram-widget.js?22';
      script.setAttribute('data-telegram-login', process.env.NEXT_PUBLIC_TELEGRAM_BOT_USERNAME || '');
      script.setAttribute('data-size', 'large');
      script.setAttribute('data-onauth', 'onTelegramAuth(user)');
      script.setAttribute('data-request-access', 'write');
      script.async = true;

      const container = document.getElementById('telegram-login');
      if (container) {
        container.appendChild(script);
        scriptLoaded.current = true;
      }
    }

    return () => {
      delete window.onTelegramAuth;
    };
  }, [router]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-100">
      <div className="bg-white p-8 rounded-lg shadow-md">
        <h1 className="text-2xl font-bold mb-6 text-center">Login with Telegram</h1>
        <div id="telegram-login" className="flex justify-center"></div>
      </div>
    </div>
  );
}
