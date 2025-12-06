"""
Connection Pool Manager for Milvus

This module manages a pool of Milvus connections to support multiple users
(up to 20 users as per architecture requirements). It handles connection
allocation, reuse, and cleanup.

Why:
- Supports multiple concurrent users
- Efficient connection management
- Prevents connection exhaustion
- Handles connection lifecycle

What:
- Manages pool of connections
- Allocates connections to users
- Reuses connections when possible
- Handles connection cleanup
"""

from typing import Dict, Optional
from threading import Lock

from ..exceptions.custom_exceptions import VectorStoreError
from ..utils.logger_setup import get_logger
from .milvus_client import MilvusClient

logger = get_logger(__name__)


class ConnectionPool:
    """
    Connection pool manager for Milvus.

    This class manages a pool of Milvus connections to support multiple
    concurrent users. It handles connection allocation and reuse.

    Why:
    - Supports 20 concurrent users requirement
    - Efficient connection management
    - Prevents connection exhaustion
    - Handles connection lifecycle

    Attributes:
        host: Milvus server host.
        port: Milvus server port.
        max_connections: Maximum number of connections in pool.
        connections: Dictionary of active connections.
        lock: Thread lock for thread-safe operations.
    """

    def __init__(
        self,
        host: str = "localhost",
        port: int = 19530,
        max_connections: int = 20,
    ):
        """
        Initialize connection pool.

        Args:
            host: Milvus server host.
            port: Milvus server port.
            max_connections: Maximum connections in pool (default: 20).
        """
        self.host = host
        self.port = port
        self.max_connections = max_connections
        self.connections: Dict[str, MilvusClient] = {}
        self.lock = Lock()

    def get_connection(self, user_id: Optional[str] = None) -> MilvusClient:
        """
        Get a connection from the pool.

        This method returns a MilvusClient connection. If a connection for
        the user already exists, it reuses it. Otherwise, it creates a new one.

        Why:
        - Reuses existing connections
        - Creates new connections when needed
        - Thread-safe operation
        - Manages connection lifecycle

        What:
        - Checks for existing connection
        - Creates new connection if needed
        - Returns client instance
        - Handles pool limits

        Args:
            user_id: Optional user identifier for connection tracking.

        Returns:
            MilvusClient: Milvus client connection.

        Raises:
            VectorStoreError: If connection limit reached or connection fails.
        """
        user_id = user_id or "default"

        with self.lock:
            # Check if connection exists for user
            if user_id in self.connections:
                logger.debug(f"Reusing connection for user: {user_id}")
                return self.connections[user_id]

            # Check pool limit
            if len(self.connections) >= self.max_connections:
                raise VectorStoreError(
                    f"Connection pool limit reached ({self.max_connections})"
                )

            # Create new connection
            logger.debug(f"Creating new connection for user: {user_id}")
            client = MilvusClient(host=self.host, port=self.port)
            client.connect()
            self.connections[user_id] = client

            return client

    def release_connection(self, user_id: Optional[str] = None) -> None:
        """
        Release a connection back to the pool.

        This method releases a connection. In the current implementation,
        connections are kept in the pool for reuse. This method can be
        used for cleanup if needed.

        Args:
            user_id: Optional user identifier.
        """
        user_id = user_id or "default"

        with self.lock:
            if user_id in self.connections:
                # Optionally disconnect, but for now we keep connections
                logger.debug(f"Connection released for user: {user_id}")

    def close_all(self) -> None:
        """
        Close all connections in the pool.

        This method closes all connections and clears the pool. It should
        be called during application shutdown.

        Why:
        - Cleanup during shutdown
        - Frees resources
        - Proper connection management

        What:
        - Disconnects all clients
        - Clears connection dictionary
        - Handles errors gracefully
        """
        with self.lock:
            for user_id, client in self.connections.items():
                try:
                    client.disconnect()
                    logger.debug(f"Disconnected client for user: {user_id}")
                except Exception as e:
                    logger.warning(f"Error disconnecting client for {user_id}: {e}")

            self.connections.clear()
            logger.info("All connections closed")

