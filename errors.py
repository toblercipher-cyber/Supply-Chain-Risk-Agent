import functools
import logging

logger = logging.getLogger("supply_chain_agent")


class UnsupportedFileTypeError(Exception):
    """Raised when an uploaded document's extension isn't supported."""
    pass


class RetrievalError(Exception):
    """Raised when a retriever (DB or RAG) fails to fetch data."""
    pass


def handle_rag_errors(step_name: str):
    """Decorator: logs and wraps failures from retrieval/RAG functions
    into a consistent RetrievalError, keeping node code clean."""

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except UnsupportedFileTypeError:
                raise
            except Exception as e:
                logger.error(f"[{step_name}] failed: {e}")
                raise RetrievalError(f"{step_name} failed: {e}") from e
        return wrapper
    return decorator