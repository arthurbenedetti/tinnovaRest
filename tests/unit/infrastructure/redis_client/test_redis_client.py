import pytest
import os
import logging
from unittest.mock import MagicMock, patch
from redis.exceptions import ConnectionError
from app.infrastructure.database.redis_client import RedisConnector

class TestRedisConnector:

    def test_init_uses_provided_uri(self):
        """Valida que o client usa a URI passada explicitamente"""
        uri = "redis://custom-host:6379"
        connector = RedisConnector(redis_uri=uri)
        assert connector.redis_uri == uri

    @patch("app.infrastructure.database.redis_client.Redis.from_url")
    def test_connect_success(self, mock_from_url):
        mock_instance = mock_from_url.return_value
        connector = RedisConnector("redis://localhost:6379")
        
        connector.connect()
        
        mock_instance.ping.assert_called_once()
        assert connector._client is not None

    @patch("app.infrastructure.database.redis_client.Redis.from_url")
    def test_connect_idempotency(self, mock_from_url, caplog):
        """Garante que múltiplas chamadas ao connect não criem novas sessões."""
        from app.infrastructure.database.redis_client import logger as redis_logger
        
        # Forçamos a propagação para o caplog capturar
        redis_logger.propagate = True
        
        connector = RedisConnector("redis://localhost:6379")
        
        with caplog.at_level(logging.INFO, logger=redis_logger.name):
            connector.connect() # Primeira conexão (Log: Successfully connected)
            connector.connect() # Segunda chamada (Log: Already initialized)
            
            # O construtor from_url deve ter sido chamado apenas uma vez
            assert mock_from_url.call_count == 1
            
            # Verificamos nos records se a mensagem de "already initialized" existe
            log_messages = [rec.message for rec in caplog.records]
            assert any("already initialized" in msg for msg in log_messages)

    @patch("app.infrastructure.database.redis_client.Redis.from_url")
    def test_connect_failure_resets_state(self, mock_from_url):
        mock_instance = mock_from_url.return_value
        mock_instance.ping.side_effect = ConnectionError("Fail")
        
        connector = RedisConnector("redis://invalid")
        
        with pytest.raises(ConnectionError):
            connector.connect()
            
        assert connector._client is None

    @patch("app.infrastructure.database.redis_client.Redis.from_url")
    def test_get_redis_auto_connects(self, mock_from_url):
        connector = RedisConnector("redis://localhost:6379")
        client_instance = connector.get_redis()
        
        mock_from_url.assert_called_once()
        assert client_instance is not None

    @patch("app.infrastructure.database.redis_client.Redis.from_url")
    def test_close_connection(self, mock_from_url):
        connector = RedisConnector("redis://localhost:6379")
        connector.connect()
        
        mock_instance = mock_from_url.return_value
        connector.close()
        
        mock_instance.close.assert_called_once()
        assert connector._client is None