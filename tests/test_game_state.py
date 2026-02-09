"""
Tests for GameState and related models
"""
import pytest
from app.models.game_state import GameState
from app.models.player import Player, create_players
from app.models.scoring import RubberBridgeScorer, determine_vulnerability, determine_dealer
from app.services.deal_generator import DealGenerator, generate_random_deal


class TestGameState:
    """Test GameState model"""

    def test_game_state_creation(self):
        """Test creating a new game state"""
        state = GameState()
        assert state.game_id is not None
        assert state.phase == 'bidding'
        assert len(state.auction) == 0
        assert state.dealer == 'N'

    def test_bidding_completion(self):
        """Test bidding completion detection"""
        state = GameState()

        # Not complete with < 4 bids
        state.auction = ['1H', 'Pass']
        assert not state.is_bidding_complete()

        # Complete with 3 passes after a bid
        state.auction = ['1H', 'Pass', 'Pass', 'Pass']
        assert state.is_bidding_complete()

        # Not complete if all passes
        state.auction = ['Pass', 'Pass', 'Pass', 'Pass']
        assert not state.is_bidding_complete()

    def test_legal_bids(self):
        """Test legal bid generation"""
        state = GameState()

        # Empty auction - can bid anything
        legal = state.get_legal_bids()
        assert 'Pass' in legal
        assert '1C' in legal
        assert '7NT' in legal

        # After 1H, must bid higher
        state.auction = ['1H']
        legal = state.get_legal_bids()
        assert '1S' in legal
        assert '1NT' in legal
        assert '2C' in legal
        assert '1C' not in legal  # Too low
        assert '1D' not in legal  # Same level, lower suit

    def test_serialization(self):
        """Test to_dict and from_dict"""
        state = GameState(
            dealer='S',
            vulnerability='NS',
            auction=['1C', 'Pass']
        )

        # Serialize
        data = state.to_dict()
        assert data['dealer'] == 'S'
        assert data['vulnerability'] == 'NS'
        assert len(data['auction']) == 2

        # Deserialize
        state2 = GameState.from_dict(data)
        assert state2.dealer == 'S'
        assert state2.vulnerability == 'NS'
        assert state2.auction == ['1C', 'Pass']


class TestPlayer:
    """Test Player model"""

    def test_player_creation(self):
        """Test creating a player"""
        player = Player(
            position='S',
            is_human=True,
            name='South',
            hand=['SA', 'HK', 'D3']
        )

        assert player.position == 'S'
        assert player.is_human
        assert len(player.hand) == 3

    def test_hcp_counting(self):
        """Test HCP calculation"""
        player = Player(
            position='N',
            is_human=False,
            name='North',
            hand=['SA', 'SK', 'HQ', 'HJ', 'D5']  # A=4, K=3, Q=2, J=1 = 10 HCP
        )

        assert player.count_hcp() == 10

    def test_hand_shape(self):
        """Test hand shape calculation"""
        player = Player(
            position='N',
            is_human=False,
            name='North',
            hand=['SA', 'SK', 'SQ', 'HK', 'HQ', 'D5', 'D4', 'D3', 'C2', 'C3', 'C4', 'C5', 'C6']
        )

        shape = player.get_hand_shape()
        assert shape == [3, 2, 3, 5]  # 3 spades, 2 hearts, 3 diamonds, 5 clubs


class TestScoring:
    """Test scoring utilities"""

    def test_contract_made(self):
        """Test scoring for made contracts"""
        scorer = RubberBridgeScorer()

        # 3NT making exactly (non-vulnerable)
        scores = scorer.calculate_contract_score(
            level=3,
            suit='NT',
            doubled=0,
            declarer_pair='NS',
            tricks_won=9,
            vulnerability=''
        )

        assert scores['NS'] > 0
        assert scores['EW'] == 0

    def test_contract_defeated(self):
        """Test scoring for defeated contracts"""
        scorer = RubberBridgeScorer()

        # 4H down 2 (non-vulnerable, undoubled)
        scores = scorer.calculate_contract_score(
            level=4,
            suit='H',
            doubled=0,
            declarer_pair='NS',
            tricks_won=8,  # Needed 10, got 8
            vulnerability=''
        )

        assert scores['NS'] == 0
        assert scores['EW'] > 0  # Defenders get penalty points

    def test_vulnerability_cycle(self):
        """Test vulnerability determination"""
        assert determine_vulnerability(1) == ''
        assert determine_vulnerability(2) == 'NS'
        assert determine_vulnerability(4) == 'Both'

    def test_dealer_cycle(self):
        """Test dealer rotation"""
        assert determine_dealer(1) == 'N'
        assert determine_dealer(2) == 'E'
        assert determine_dealer(3) == 'S'
        assert determine_dealer(4) == 'W'
        assert determine_dealer(5) == 'N'


class TestDealGenerator:
    """Test deal generator"""

    def test_generate_deal(self):
        """Test basic deal generation"""
        deal = generate_random_deal()

        assert 'dealer' in deal
        assert 'vulnerability' in deal
        assert 'hands' in deal

        # Check all positions have cards
        hands = deal['hands']
        assert len(hands) == 4
        for pos in ['N', 'S', 'E', 'W']:
            assert pos in hands
            assert len(hands[pos]) == 13

        # Check all 52 cards distributed
        all_cards = []
        for hand in hands.values():
            all_cards.extend(hand)
        assert len(all_cards) == 52
        assert len(set(all_cards)) == 52  # All unique

    def test_hcp_constraint(self):
        """Test deal generation with HCP constraint"""
        generator = DealGenerator()
        deal = generator.generate_deal(min_hcp=10, position='S')

        south_hand = deal['hands']['S']
        hcp = generator._count_hcp(south_hand)
        assert hcp >= 10

    def test_pbn_format(self):
        """Test PBN formatting"""
        generator = DealGenerator()
        deal = generator.generate_deal(dealer='N')

        pbn = generator.format_deal_pbn(deal)
        assert pbn.startswith('N:')
        assert len(pbn) > 20  # Should be a substantial string
