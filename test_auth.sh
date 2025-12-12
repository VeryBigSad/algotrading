#!/bin/bash

echo "=== Testing Algotrading Auth API ==="
echo ""

BASE_URL="http://localhost:8000"

echo "1. Health check..."
curl -s "$BASE_URL/health" | jq '.'
echo ""

echo "2. Root endpoint..."
curl -s "$BASE_URL/" | jq '.'
echo ""

echo "3. Protected route without auth (should fail with 403)..."
curl -s -w "\nHTTP Status: %{http_code}\n" "$BASE_URL/api/v1/me"
echo ""

echo "=== Manual Test Instructions ==="
echo "To test full flow:"
echo "1. Get Telegram bot token from @BotFather"
echo "2. Add to backend .env: TELEGRAM_BOT_TOKEN=your_token"
echo "3. Add bot username to frontend .env.local: NEXT_PUBLIC_TELEGRAM_BOT_USERNAME=yourbot"
echo "4. Start backend: cd services/backend && uvicorn app.main:app --reload"
echo "5. Start frontend: cd services/frontend && npm run dev"
echo "6. Visit http://localhost:3000/auth/telegram"
echo "7. Click Telegram widget and authorize"
echo "8. Should redirect to /dashboard with user info"
