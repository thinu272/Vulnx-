"""  
Celery tasks are synchronous by default, but our DB layer (Beanie/Motor) and
scanner runners are async. This helper spins a fresh event loop per task
invocation and ensures Beanie is initialized in that loop/worker process.
"""
import asyncio
import sys
import logging

from app.db.mongodb import init_db

logger = logging.getLogger(__name__)
_loop_contexts = {}  # Track per-loop initialization


def run_async(coro):
    """Run async code in a Celery task (sync context)."""
    # Always create a fresh loop to avoid event loop conflicts in forked workers
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        # Initialize DB if not already done for this loop
        loop_id = id(loop)
        if loop_id not in _loop_contexts:
            loop.run_until_complete(init_db())
            _loop_contexts[loop_id] = True
        
        return loop.run_until_complete(coro)
    except Exception as e:
        logger.error(f"Async task failed: {e}", exc_info=True)
        raise
    finally:
        # Clean up this loop's entry
        if id(loop) in _loop_contexts:
            del _loop_contexts[id(loop)]
        # Don't close the loop; let GC handle it when loop object dies
