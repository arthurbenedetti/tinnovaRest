# app/infrastructure/database/redis_client.py

import os
import logging
from typing import Optional
from redis import Redis
from redis.exceptions import ConnectionError, TimeoutError

from app.infrastructure.logger import get_logger

logger = get_logger()

class RedisConnector:
    def __init__(
        self,
        redis_uri: Optional[str] = os.getenv("REDIS_URI", "redis://localhost:6379"),
    ):
        """
        Initialize the Redis wrapper.
        
        :param redis_uri: Connection string (e.g., "redis://localhost:6379"). 
                          Defaults to REDIS_URI env var or "redis://localhost:6379".
        """
        self.redis_uri = redis_uri
        self._client: Optional[Redis] = None

    def connect(self):
        """
        Establishes the connection to Redis using the configured URI.
        Should be called once during application startup.
        """
        if self._client:
            logger.info("Redis client already initialized.")
            return

        try:
            self._client = Redis.from_url(
                self.redis_uri,
                socket_connect_timeout=5,
                socket_keepalive=True,
                health_check_interval=30,
            )

            # Test the connection
            self._client.ping()
            logger.info(f"Successfully connected to Redis")

        except (ConnectionError, TimeoutError) as e:
            logger.error(f"Failed to connect to Redis: {e}")
            self._client = None
            raise e

    def get_redis(self) -> Redis:
        """
        Returns the Redis client instance. Raises an error if not connected.
        """
        if self._client is None:
            # Auto-connect if not connected (optional, but convenient)
            try:
                self.connect()
            except Exception:
                raise ConnectionError("Redis is not connected. Call connect() first.")

        return self._client

    def close(self):
        """
        Closes the Redis connection.
        Should be called during application shutdown.
        """
        if self._client:
            self._client.close()
            logger.info("Redis connection closed.")
            self._client = None



