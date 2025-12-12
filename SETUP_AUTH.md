# Phase 1: Authentication Setup

## Backend Setup

1. Create `.env` from example:
```bash
cd services/backend
cp .env.example .env
```

2. Get Telegram Bot Token:
- Message @BotFather on Telegram
- Send `/newbot` and follow instructions
- Copy token to `.env` as `TELEGRAM_BOT_TOKEN`
- Note bot username (e.g., `yourbot`) for frontend config

3. Generate JWT secret:
```bash
openssl rand -hex 32
```
Copy to `.env` as `JWT_SECRET`

4. Start backend:
```bash
cd services
docker-compose up -d postgres-main postgres-timeseries
cd ../backend
uvicorn app.main:app --reload --port 8000
```

## Frontend Setup

1. Create `.env.local`:
```bash
cd services/frontend
cp .env.local.example .env.local
```

2. Set bot username in `.env.local`:
```
NEXT_PUBLIC_TELEGRAM_BOT_USERNAME=yourbot
```

3. Install dependencies and start:
```bash
npm install
npm run dev
```

## Testing

### Backend API Test

1. Health check:
```bash
curl http://localhost:8000/health
```

2. Test protected route without auth (should fail):
```bash
curl http://localhost:8000/api/v1/me
```

### Full Flow Test

1. Open http://localhost:3000/auth/telegram
2. Click Telegram login widget
3. Authorize via Telegram
4. Should redirect to dashboard showing your telegram_id
5. Verify token stored in localStorage (browser DevTools)

### Manual JWT Test

If you have a valid token:
```bash
TOKEN="your_jwt_token_here"
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/v1/me
```

## Verification Checklist

- [ ] Backend starts without errors
- [ ] Database tables created (users table exists)
- [ ] Telegram widget loads on /auth/telegram
- [ ] Telegram login redirects to backend webhook
- [ ] JWT returned and stored
- [ ] Dashboard shows user info
- [ ] /api/v1/me works with valid token
- [ ] /api/v1/me fails (401) without token
- [ ] Logout clears token and redirects

## Troubleshooting

**"Invalid Telegram authentication"**
- Check TELEGRAM_BOT_TOKEN is correct
- Ensure bot username matches in frontend config

**"CORS error"**
- Verify CORS_ORIGINS in backend .env includes http://localhost:3000
- Check backend is running on port 8000

**"User not found" after login**
- Database connection issue
- Check postgres is running: `docker-compose ps`
