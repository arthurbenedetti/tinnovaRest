# app/api/repositories/conversion_repository.py

import os
from abc import ABC, abstractmethod
from typing import Optional
from app.infrastructure.http.http_client import HttpClient
from app.infrastructure.database.redis_client import RedisConnector
from app.infrastructure.logger import get_logger
from app.exceptions.exceptions import ExternalAPIError

logger = get_logger()


class AbstractConversionRepository(ABC):
    @abstractmethod
    def get_usd_to_brl(self) -> float:
        """Fetches USD to BRL conversion rate with caching and fallback."""
        pass


class ConversionRepository(AbstractConversionRepository):
    def __init__(
        self,
        http_client: HttpClient,
        redis_client: RedisConnector,
        economia_api_url: str = os.getenv(
            "ECONOMIA_API_URL",
            "https://economia.awesomeapi.com.br/json/last/USD-BRL"
        ),
        frankfurter_api_url: str = os.getenv(
            "FRANKFURTER_API_URL",
            "https://api.frankfurter.app/latest?from=USD&to=BRL"
        ),
        redis_cache_key: str = os.getenv("USD_TO_BRL_KEY", "usd_to_brl_rate"),
        redis_cache_ttl: int = 3600,
    ):
        self.http_client = http_client
        self.redis_client = redis_client
        self.economia_api_url = economia_api_url
        self.frankfurter_api_url = frankfurter_api_url
        self.redis_cache_key = redis_cache_key
        self.redis_cache_ttl = redis_cache_ttl


    def _get_from_awesome_api(self) -> Optional[float]:
        """
        Fetches USD to BRL rate from economia.awesomeapi.com.br.
        Returns the conversion rate or None if the request fails.
        """
        try:
            logger.debug("Fetching USD to BRL from AwesomeAPI...")
            response = self.http_client.request("GET", self.economia_api_url, raise_for_status=True)
            
            if response.status_code == 200:
                data = response.json()
                # Response format: {"USDBRL": {"bid": "5.12", "ask": "5.13", ...}}
                rate = float(data.get("USDBRL", {}).get("bid"))
                logger.info(f"USD to BRL rate from AwesomeAPI: {rate}")
                return rate
            
            logger.warning(f"AwesomeAPI returned status {response.status_code}")
            return None
            
        except Exception as e:
            logger.warning(f"Failed to fetch from AwesomeAPI: {e}")
            return None


    def _get_from_frankfurter_api(self) -> Optional[float]:
        """
        Fetches USD to BRL rate from api.frankfurter.app.
        Returns the conversion rate or None if the request fails.
        """
        try:
            logger.debug("Fetching USD to BRL from Frankfurter API...")
            response = self.http_client.request("GET", self.frankfurter_api_url, raise_for_status=True)
            
            if response.status_code == 200:
                data = response.json()
                # Response format: {"rates": {"BRL": "5.12"}}
                rate = float(data.get("rates", {}).get("BRL"))
                logger.info(f"USD to BRL rate from Frankfurter API: {rate}")
                return rate
            
            logger.warning(f"Frankfurter API returned status {response.status_code}")
            return None
            
        except Exception as e:
            logger.warning(f"Failed to fetch from Frankfurter API: {e}")
            return None


    def get_usd_to_brl(self) -> float:
        """
        Fetches USD to BRL conversion rate with the following strategy:
        1. Check Redis cache first
        2. Try AwesomeAPI endpoint
        3. Fall back to Frankfurter API
        4. Cache the result in Redis for 1 hour
        
        :return: The current USD to BRL conversion rate
        :raises ExternalAPIError: If both APIs fail
        """
        try:
            cached_rate = self.redis_client.get_redis().get(self.redis_cache_key)
            if cached_rate:
                rate = float(cached_rate)
                logger.debug(f"USD to BRL rate from cache: {rate}")
                return rate
        except Exception as e:
            logger.warning(f"Failed to retrieve from Redis cache: {e}")

        rate = self._get_from_awesome_api()
        
        if rate is None:
            rate = self._get_from_frankfurter_api()
        
        if rate is None:
            logger.error("Failed to fetch USD to BRL rate from both APIs")
            raise ExternalAPIError("Unable to fetch USD to BRL conversion rate from external APIs")
        
        try:
            self.redis_client.get_redis().setex(
                self.redis_cache_key,
                self.redis_cache_ttl,
                str(rate)
            )
            logger.debug(f"Cached USD to BRL rate in Redis: {rate}")
        except Exception as e:
            logger.warning(f"Failed to cache rate in Redis: {e}")
        
        return rate
