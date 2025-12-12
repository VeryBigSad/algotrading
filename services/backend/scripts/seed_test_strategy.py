import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.database import SessionLocal, Base, engine
from app.models.strategies import Strategy

Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    existing = db.query(Strategy).filter(Strategy.name == 'Test SMA').first()
    if existing:
        print(f"Strategy 'Test SMA' already exists (ID: {existing.id})")
    else:
        test_strategy = Strategy(
            name='Test SMA',
            class_name='TestStrategy',
            parameters={'fast_period': 10, 'slow_period': 30},
            is_active=True,
            trading_mode='paper',
            description='Simple SMA crossover test strategy'
        )
        db.add(test_strategy)
        db.commit()
        db.refresh(test_strategy)
        print(f"Created test strategy (ID: {test_strategy.id})")

    strategies = db.query(Strategy).all()
    print(f"\nAll strategies in DB:")
    for s in strategies:
        print(f"  - {s.name} (ID: {s.id}, Active: {s.is_active}, Mode: {s.trading_mode})")

finally:
    db.close()
