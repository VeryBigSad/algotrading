import logging
import importlib
from typing import List, Tuple, Type, Dict, Any
from sqlalchemy.orm import Session
from app.models.strategies import Strategy
from app.trading.strategies.base import BaseStrategy

logger = logging.getLogger(__name__)


def load_strategies_from_db(db: Session) -> List[Tuple[Type[BaseStrategy], Dict[str, Any], int]]:
    try:
        strategies = db.query(Strategy).filter(Strategy.is_active == True).all()

        if not strategies:
            logger.warning("No active strategies found in database")
            return []

        loaded_strategies = []

        for strategy in strategies:
            try:
                strategy_class = _import_strategy_class(strategy.class_name)

                if strategy_class is None:
                    logger.error(f"Failed to load strategy class: {strategy.class_name}")
                    continue

                params = strategy.parameters or {}
                params['strategy_id'] = strategy.id
                params['strategy_name'] = strategy.name

                loaded_strategies.append((strategy_class, params, strategy.id))
                logger.info(f"Loaded strategy: {strategy.name} ({strategy.class_name})")

            except Exception as e:
                logger.error(f"Error loading strategy {strategy.name}: {e}")
                continue

        logger.info(f"Successfully loaded {len(loaded_strategies)} strategies from database")
        return loaded_strategies

    except Exception as e:
        logger.error(f"Error querying strategies from database: {e}")
        return []


def _import_strategy_class(class_name: str) -> Type[BaseStrategy] | None:
    try:
        module_path = f"app.trading.strategies.{class_name.lower()}"
        module = importlib.import_module(module_path)
        strategy_class = getattr(module, class_name)

        if not issubclass(strategy_class, BaseStrategy):
            logger.error(f"{class_name} is not a subclass of BaseStrategy")
            return None

        return strategy_class

    except ImportError as e:
        logger.error(f"Failed to import strategy module {class_name}: {e}")
        return None
    except AttributeError as e:
        logger.error(f"Strategy class {class_name} not found in module: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error importing strategy {class_name}: {e}")
        return None
