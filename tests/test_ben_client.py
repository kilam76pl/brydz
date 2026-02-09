"""
Tests for BenClient

Note: These tests assume Ben Engine is NOT running.
They test error handling and fallback behavior.
"""
import pytest
from app.services.ben_client import BenClient, BenAPIError


class TestBenClientBasic:
    """Test basic BenClient functionality"""

    def test_client_creation(self):
        """Test creating a BenClient instance"""
        client = BenClient(base_url='http://localhost:8085')
        assert client.base_url == 'http://localhost:8085'
        assert client.timeout == 10

    def test_client_with_custom_timeout(self):
        """Test creating client with custom timeout"""
        client = BenClient(base_url='http://localhost:8085', timeout=5)
        assert client.timeout == 5

    def test_context_manager(self):
        """Test using BenClient as context manager"""
        with BenClient(base_url='http://localhost:8085') as client:
            assert client is not None


class TestBenClientAvailability:
    """Test Ben API availability checking"""

    def test_is_available_when_not_running(self):
        """Test availability check when Ben is not running"""
        client = BenClient(base_url='http://localhost:8085')
        # Should return False when Ben is not running
        available = client.is_available()
        assert isinstance(available, bool)
        # Note: This will be False unless Ben is actually running


class TestBenClientFallbacks:
    """Test fallback behavior when Ben API is unavailable"""

    def test_get_bid_fallback(self):
        """Test that get_bid returns fallback when Ben unavailable"""
        client = BenClient(base_url='http://localhost:9999')  # Wrong port

        result = client.get_bid(
            hand='AKQ.JT9.876.543',
            seat='S',
            dealer='N',
            vulnerability='',
            auction=[]
        )

        # Should return fallback
        assert 'bid' in result
        assert result.get('fallback') is True

    def test_get_lead_fallback(self):
        """Test that get_lead returns fallback when Ben unavailable"""
        client = BenClient(base_url='http://localhost:9999')

        result = client.get_lead(
            hand='AKQ.JT9.876.543',
            auction=['1H', 'Pass', '4H', 'Pass', 'Pass', 'Pass']
        )

        # Should return fallback
        assert 'card' in result
        assert result.get('fallback') is True

    def test_get_play_fallback(self):
        """Test that get_play returns fallback when Ben unavailable"""
        client = BenClient(base_url='http://localhost:9999')

        result = client.get_play(
            hand='AKQ.JT9.876.543',
            dummy='432.876.AKQ.JT9',
            position='S',
            auction=['1H', 'Pass', '4H', 'Pass', 'Pass', 'Pass'],
            played_cards=[]
        )

        # Should return fallback
        assert 'card' in result
        assert result.get('fallback') is True

    def test_explain_bid_fallback(self):
        """Test that explain_bid returns fallback when Ben unavailable"""
        client = BenClient(base_url='http://localhost:9999')

        result = client.explain_bid(
            auction=['1C'],
            bid='1H'
        )

        # Should return fallback
        assert 'bid' in result
        assert 'explanation' in result


class TestBenClientHelpers:
    """Test helper methods"""

    def test_format_vulnerability(self):
        """Test vulnerability formatting"""
        client = BenClient()

        assert client._format_vulnerability('') == 'None'
        assert client._format_vulnerability('NS') == 'NS'
        assert client._format_vulnerability('EW') == 'EW'
        assert client._format_vulnerability('Both') == 'Both'

    def test_get_first_card_from_hand(self):
        """Test extracting first card from hand"""
        client = BenClient()

        # Spades present
        card = client._get_first_card_from_hand('AKQ.JT9.876.543')
        assert card[0] == 'S'  # Suit is S
        assert card[1] == 'A'  # Rank is A

        # No spades, has hearts
        card = client._get_first_card_from_hand('.AKQ.876.543')
        assert card[0] == 'H'  # Suit is H
        assert card[1] == 'A'  # Rank is A


# Integration tests - only run if Ben is actually running
# Mark as skip by default
@pytest.mark.skipif(True, reason="Ben Engine must be running for integration tests")
class TestBenClientIntegration:
    """Integration tests with actual Ben Engine"""

    def test_get_bid_real(self):
        """Test real bid request to Ben Engine"""
        client = BenClient()

        if not client.is_available():
            pytest.skip("Ben Engine not available")

        result = client.get_bid(
            hand='AKQ2.JT98.876.54',
            seat='N',
            dealer='N',
            vulnerability='',
            auction=[]
        )

        assert 'bid' in result
        assert 'candidates' in result

    def test_availability(self):
        """Test that Ben Engine is reachable"""
        client = BenClient()
        assert client.is_available() is True
