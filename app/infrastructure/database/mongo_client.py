# app/infrastructure/database/mongo_client.py

import os
import logging
from typing import Optional
from pymongo import MongoClient
from pymongo.database import Database
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

from app.infrastructure.logger import get_logger

logger = get_logger()

class MongoConnector:
    def __init__(self, mongo_uri: Optional[str] = None, db_name: Optional[str] = None):
        """
        Initialize the MongoDB wrapper.
        
        :param mongo_uri: Connection string (e.g., "mongodb://localhost:27017"). 
                          Defaults to MONGO_URI env var if not provided.
        :param db_name: Database name. 
                        Defaults to MONGO_DB_NAME env var if not provided.
        """
        # Prioritize arguments, fall back to environment variables
        self.mongo_uri = mongo_uri or os.getenv("MONGO_URI")
        self.db_name = db_name or os.getenv("MONGO_DB_NAME")
        
        self._client: Optional[MongoClient] = None
        self._db: Optional[Database] = None

    def connect(self):
        """
        Establishes the connection to MongoDB using the configured parameters.
        Should be called once during application startup.
        """
        if self._client:
            logger.info("MongoDB client already initialized.")
            return

        if not self.mongo_uri or not self.db_name:
            raise ValueError("MongoDB URI and Database Name must be provided via constructor or environment variables.")

        try:
            self._client = MongoClient(self.mongo_uri, serverSelectionTimeoutMS=5000)
            self._db = self._client[self.db_name]
            self._client.admin.command('ping')
            logger.info(f"Successfully connected to MongoDB database: {self.db_name}")
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            self._client = None
            self._db = None
            raise e

    def get_db(self) -> Database:
        """
        Returns the database instance. Raises an error if not connected.
        """
        if self._db is None:
            # Auto-connect if not connected (optional, but convenient)
            try:
                self.connect()
            except Exception:
                raise ConnectionError("MongoDB is not connected. Call connect() first.")
        
        return self._db

    def close(self):
        """
        Closes the MongoDB connection.
        Should be called during application shutdown.
        """
        if self._client:
            self._client.close()
            logger.info("MongoDB connection closed.")
            self._client = None
            self._db = None
