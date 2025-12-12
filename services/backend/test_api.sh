#!/bin/bash

# Test script for Phase 3 REST API endpoints
# Prerequisites: Backend running, JWT token obtained via /auth/login

TOKEN="${JWT_TOKEN:-your_token_here}"
BASE_URL="http://localhost:8000"

echo "Testing Phase 3 REST API Endpoints"
echo "===================================="
echo ""

# Health check
echo "1. Health check"
curl -s "${BASE_URL}/health"
echo -e "\n"

# Get all strategies
echo "2. GET /api/v1/strategies"
curl -s -H "Authorization: Bearer ${TOKEN}" "${BASE_URL}/api/v1/strategies"
echo -e "\n"

# Create strategy
echo "3. POST /api/v1/strategies"
curl -s -X POST \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "TestStrategy",
    "class_name": "TestStrategy",
    "parameters": {"period": 20},
    "trading_mode": "paper",
    "description": "Test strategy for MVP"
  }' \
  "${BASE_URL}/api/v1/strategies"
echo -e "\n"

# Get positions
echo "4. GET /api/v1/positions"
curl -s -H "Authorization: Bearer ${TOKEN}" "${BASE_URL}/api/v1/positions"
echo -e "\n"

# Get orders
echo "5. GET /api/v1/orders"
curl -s -H "Authorization: Bearer ${TOKEN}" "${BASE_URL}/api/v1/orders?limit=10"
echo -e "\n"

# Get P&L
echo "6. GET /api/v1/pnl"
curl -s -H "Authorization: Bearer ${TOKEN}" "${BASE_URL}/api/v1/pnl"
echo -e "\n"

# Update strategy
echo "7. PATCH /api/v1/strategies/1"
curl -s -X PATCH \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "parameters": {"period": 30},
    "description": "Updated test strategy"
  }' \
  "${BASE_URL}/api/v1/strategies/1"
echo -e "\n"

# Start strategy
echo "8. POST /api/v1/strategies/1/start"
curl -s -X POST \
  -H "Authorization: Bearer ${TOKEN}" \
  "${BASE_URL}/api/v1/strategies/1/start"
echo -e "\n"

# Wait a bit
sleep 2

# Stop strategy
echo "9. POST /api/v1/strategies/1/stop"
curl -s -X POST \
  -H "Authorization: Bearer ${TOKEN}" \
  "${BASE_URL}/api/v1/strategies/1/stop"
echo -e "\n"

# Delete strategy
echo "10. DELETE /api/v1/strategies/1"
curl -s -X DELETE \
  -H "Authorization: Bearer ${TOKEN}" \
  "${BASE_URL}/api/v1/strategies/1"
echo -e "\n"

echo "Tests complete!"
