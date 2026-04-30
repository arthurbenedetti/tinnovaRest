import pytest
import os
from unittest.mock import MagicMock, patch
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from app.infrastructure.database.mongo_client import MongoConnector

class TestMongoConnector:

    def test_init_prioritizes_arguments_over_env(self, monkeypatch):
        """Valida que argumentos do construtor têm precedência sobre env vars."""
        monkeypatch.setenv("MONGO_URI", "mongodb://env-url:27017")
        monkeypatch.setenv("MONGO_DB_NAME", "env_db")

        # Inicia com argumentos explícitos
        connector = MongoConnector(mongo_uri="mongodb://arg-url:27017", db_name="arg_db")
        
        assert connector.mongo_uri == "mongodb://arg-url:27017"
        assert connector.db_name == "arg_db"

    def test_init_falls_back_to_env_vars(self, monkeypatch):
        """Valida que o client busca no ambiente se o construtor for vazio."""
        monkeypatch.setenv("MONGO_URI", "mongodb://env-url:27017")
        monkeypatch.setenv("MONGO_DB_NAME", "env_db")

        connector = MongoConnector()
        
        assert connector.mongo_uri == "mongodb://env-url:27017"
        assert connector.db_name == "env_db"

    @patch("app.infrastructure.database.mongo_client.MongoClient")
    def test_connect_success(self, mock_pymongo_client):
        """Valida fluxo de conexão bem-sucedida e execução do ping."""
        # Setup do mock
        mock_instance = mock_pymongo_client.return_value
        connector = MongoConnector("mongodb://localhost", "test_db")
        
        connector.connect()
        
        # Verifica se tentou conectar e pingar
        mock_pymongo_client.assert_called_once_with("mongodb://localhost", serverSelectionTimeoutMS=5000)
        mock_instance.admin.command.assert_called_with('ping')
        assert connector._client is not None
        assert connector._db is not None

    @patch("app.infrastructure.database.mongo_client.MongoClient")
    def test_connect_failure_resets_state(self, mock_pymongo_client):
        """Valida que o estado é resetado para None se o banco estiver offline."""
        mock_instance = mock_pymongo_client.return_value
        mock_instance.admin.command.side_effect = ServerSelectionTimeoutError("Timeout")
        
        connector = MongoConnector("mongodb://localhost", "test_db")
        
        with pytest.raises(ServerSelectionTimeoutError):
            connector.connect()
            
        # Garante que não ficaram objetos 'mortos' no connector
        assert connector._client is None
        assert connector._db is None

    @patch("app.infrastructure.database.mongo_client.MongoClient")
    def test_get_db_auto_connects(self, mock_pymongo_client):
        """Valida o comportamento de 'Lazy Loading' (conectar apenas quando precisar)."""
        connector = MongoConnector("mongodb://localhost", "test_db")
        
        # Simulamos o acesso ao DB sem ter chamado .connect() antes
        db = connector.get_db()
        
        # O mock_pymongo_client deve ter sido chamado automaticamente
        mock_pymongo_client.assert_called_once()
        assert db is not None

    def test_connect_raises_value_error_if_no_config(self, monkeypatch):
        """Garante erro claro se não houver URI nem DB_NAME configurados."""
        monkeypatch.delenv("MONGO_URI", raising=False)
        monkeypatch.delenv("MONGO_DB_NAME", raising=False)
        
        connector = MongoConnector()
        with pytest.raises(ValueError, match="must be provided"):
            connector.connect()

    @patch("app.infrastructure.database.mongo_client.MongoClient")
    def test_close_connection(self, mock_pymongo_client):
        """Valida o encerramento da conexão."""
        connector = MongoConnector("mongodb://localhost", "test_db")
        connector.connect()
        
        connector.close()
        
        # Verifica se o método close do PyMongo foi chamado
        mock_pymongo_client.return_value.close.assert_called_once()
        assert connector._client is None