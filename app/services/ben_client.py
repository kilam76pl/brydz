"""
BenClient - Client for Ben Engine REST API

Provides interface to Ben AI engine for bidding, card play, and hints
"""
import requests
from typing import Dict, Optional, List
import time
import logging
from flask import current_app

logger = logging.getLogger(__name__)


class BenAPIError(Exception):
    """Exception raised when Ben API call fails"""
    pass


class BenClient:
    """
    Client for communicating with Ben Engine REST API

    Ben Engine provides AI for bidding and card play decisions.
    It runs as a separate service on port 8085.
    """

    def __init__(self, base_url: Optional[str] = None, timeout: int = 10):
        """
        Initialize Ben API client

        Args:
            base_url: Base URL for Ben API (default from config)
            timeout: Request timeout in seconds
        """
        self.base_url = base_url or self._get_config_url()
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })

    def _get_config_url(self) -> str:
        """Get Ben API URL from Flask config"""
        try:
            return current_app.config.get('BEN_API_URL', 'http://localhost:8085')
        except RuntimeError:
            # Outside Flask context
            return 'http://localhost:8085'

    def is_available(self) -> bool:
        """
        Check if Ben Engine is available

        Returns:
            True if Ben API is reachable, False otherwise
        """
        try:
            response = self.session.get(
                f"{self.base_url}/",
                timeout=2
            )
            return response.status_code == 200
        except requests.exceptions.RequestException as e:
            logger.warning(f"Ben API not available: {e}")
            return False

    def get_bid(
        self,
        hand: str,
        seat: str,
        dealer: str,
        vulnerability: str,
        auction: List[str]
    ) -> Dict:
        """
        Get AI bid from Ben Engine

        Args:
            hand: Hand in format "AKQJ.T98.765.432" (suits: S.H.D.C)
            seat: Player position ('N', 'S', 'E', 'W')
            dealer: Dealer position ('N', 'S', 'E', 'W')
            vulnerability: Vulnerability ('', 'NS', 'EW', 'Both')
            auction: List of bids so far ['1C', 'Pass', '1H', ...]

        Returns:
            Dict with bid information:
            {
                'bid': '1H',
                'candidates': [
                    {'bid': '1H', 'score': 0.85},
                    {'bid': '1S', 'score': 0.12},
                    ...
                ],
                'hcp': 12,
                'shape': [4, 5, 2, 2]
            }
        """
        # Ben API expects auction as space-separated string
        auction_str = ' '.join(auction) if auction else ''

        params = {
            'hand': hand,
            'seat': seat,
            'dealer': dealer,
            'vul': self._format_vulnerability(vulnerability),
            'auction': auction_str
        }

        try:
            response = self._make_request('GET', '/bid', params=params)
            return response
        except BenAPIError as e:
            logger.error(f"Ben API bid error: {e}")
            # Return fallback bid
            return {
                'bid': 'Pass',
                'candidates': [{'bid': 'Pass', 'score': 1.0}],
                'fallback': True
            }

    def get_lead(
        self,
        hand: str,
        auction: List[str]
    ) -> Dict:
        """
        Get AI opening lead from Ben Engine

        Args:
            hand: Hand in format "AKQJ.T98.765.432"
            auction: Complete auction including final contract

        Returns:
            Dict with card information:
            {
                'card': 'SA',
                'candidates': [
                    {'card': 'SA', 'score': 0.75},
                    {'card': 'HK', 'score': 0.15},
                    ...
                ]
            }
        """
        auction_str = ' '.join(auction)

        params = {
            'hand': hand,
            'auction': auction_str
        }

        try:
            response = self._make_request('GET', '/lead', params=params)
            return response
        except BenAPIError as e:
            logger.error(f"Ben API lead error: {e}")
            # Return fallback - first card in hand
            return {
                'card': self._get_first_card_from_hand(hand),
                'candidates': [],
                'fallback': True
            }

    def get_play(
        self,
        hand: str,
        dummy: str,
        position: str,
        auction: List[str],
        played_cards: List[str]
    ) -> Dict:
        """
        Get AI card play from Ben Engine

        Args:
            hand: Current player's hand
            dummy: Dummy hand (visible)
            position: Current player's position
            auction: Complete auction
            played_cards: Cards played so far in format ['SA', 'HK', ...]

        Returns:
            Dict with card to play:
            {
                'card': 'HQ',
                'candidates': [
                    {'card': 'HQ', 'score': 0.82},
                    ...
                ]
            }
        """
        auction_str = ' '.join(auction)
        played_str = ' '.join(played_cards) if played_cards else ''

        params = {
            'hand': hand,
            'dummy': dummy,
            'position': position,
            'auction': auction_str,
            'played': played_str
        }

        try:
            response = self._make_request('GET', '/play', params=params)
            return response
        except BenAPIError as e:
            logger.error(f"Ben API play error: {e}")
            # Return fallback - first legal card
            return {
                'card': self._get_first_card_from_hand(hand),
                'candidates': [],
                'fallback': True
            }

    def explain_bid(
        self,
        auction: List[str],
        bid: str
    ) -> Dict:
        """
        Get explanation for a bid from Ben Engine

        Args:
            auction: Auction up to (but not including) the bid to explain
            bid: Bid to explain

        Returns:
            Dict with explanation:
            {
                'bid': '1H',
                'explanation': 'Shows 5+ hearts, 12-21 HCP'
            }
        """
        auction_str = ' '.join(auction) if auction else ''

        params = {
            'auction': auction_str,
            'bid': bid
        }

        try:
            response = self._make_request('GET', '/explain', params=params)
            return response
        except BenAPIError as e:
            logger.error(f"Ben API explain error: {e}")
            return {
                'bid': bid,
                'explanation': f"Bid: {bid}",
                'fallback': True
            }

    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict] = None,
        json: Optional[Dict] = None,
        retries: int = 2
    ) -> Dict:
        """
        Make HTTP request to Ben API with retry logic

        Args:
            method: HTTP method ('GET' or 'POST')
            endpoint: API endpoint (e.g., '/bid')
            params: URL parameters
            json: JSON body for POST requests
            retries: Number of retry attempts

        Returns:
            Response JSON as dict

        Raises:
            BenAPIError: If request fails after retries
        """
        url = f"{self.base_url}{endpoint}"
        last_error = None

        for attempt in range(retries + 1):
            try:
                if attempt > 0:
                    # Exponential backoff
                    wait_time = 0.5 * (2 ** (attempt - 1))
                    logger.info(f"Retrying Ben API request (attempt {attempt + 1}/{retries + 1}) after {wait_time}s")
                    time.sleep(wait_time)

                if method.upper() == 'GET':
                    response = self.session.get(
                        url,
                        params=params,
                        timeout=self.timeout
                    )
                elif method.upper() == 'POST':
                    response = self.session.post(
                        url,
                        json=json,
                        params=params,
                        timeout=self.timeout
                    )
                else:
                    raise ValueError(f"Unsupported HTTP method: {method}")

                response.raise_for_status()
                return response.json()

            except requests.exceptions.Timeout as e:
                last_error = f"Request timeout: {e}"
                logger.warning(f"Ben API timeout on attempt {attempt + 1}: {e}")

            except requests.exceptions.ConnectionError as e:
                last_error = f"Connection error: {e}"
                logger.warning(f"Ben API connection error on attempt {attempt + 1}: {e}")

            except requests.exceptions.HTTPError as e:
                last_error = f"HTTP error: {e}"
                logger.error(f"Ben API HTTP error: {e}")
                # Don't retry on 4xx errors
                if 400 <= e.response.status_code < 500:
                    break

            except requests.exceptions.RequestException as e:
                last_error = f"Request error: {e}"
                logger.error(f"Ben API request error: {e}")

        # All retries failed
        raise BenAPIError(f"Ben API request failed after {retries + 1} attempts: {last_error}")

    def _format_vulnerability(self, vulnerability: str) -> str:
        """
        Format vulnerability for Ben API

        Args:
            vulnerability: Our format ('', 'NS', 'EW', 'Both')

        Returns:
            Ben format vulnerability string
        """
        vuln_map = {
            '': 'None',
            'NS': 'NS',
            'EW': 'EW',
            'Both': 'Both'
        }
        return vuln_map.get(vulnerability, 'None')

    def _get_first_card_from_hand(self, hand: str) -> str:
        """
        Extract first card from hand string (fallback helper)

        Args:
            hand: Hand in format "AKQJ.T98.765.432"

        Returns:
            First card (e.g., 'SA')
        """
        # Remove dots and get first rank
        cards = hand.replace('.', '')
        if len(cards) >= 1:
            # Parse format - assume suits in order S.H.D.C
            suits = hand.split('.')
            if suits[0]:  # Spades
                return f"S{suits[0][0]}"
            elif len(suits) > 1 and suits[1]:  # Hearts
                return f"H{suits[1][0]}"
            elif len(suits) > 2 and suits[2]:  # Diamonds
                return f"D{suits[2][0]}"
            elif len(suits) > 3 and suits[3]:  # Clubs
                return f"C{suits[3][0]}"

        return 'S2'  # Ultimate fallback

    def close(self):
        """Close the session"""
        self.session.close()

    def __enter__(self):
        """Context manager entry"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()


# Convenience function for easy access
def create_ben_client(base_url: Optional[str] = None) -> BenClient:
    """
    Create a Ben client instance

    Args:
        base_url: Optional base URL override

    Returns:
        BenClient instance
    """
    return BenClient(base_url=base_url)
