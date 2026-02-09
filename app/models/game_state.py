"""
GameState model - manages complete game state including bidding and play phases
"""
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
import uuid
import json


@dataclass
class GameState:
    """
    Central game state management for a bridge game

    Tracks all aspects of the game from deal to final scoring
    """

    # Identification
    game_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    # Game phase
    phase: str = 'bidding'  # 'bidding', 'play', 'completed'

    # Deal information (stored as dict to avoid bridgebots dependency here)
    deal_data: Dict = field(default_factory=dict)
    dealer: str = 'N'  # 'N', 'S', 'E', 'W'
    vulnerability: str = ''  # '', 'NS', 'EW', 'Both'

    # Bidding phase
    auction: List[str] = field(default_factory=list)  # ['1C', 'Pass', '1H', ...]
    contract_level: Optional[int] = None  # 1-7
    contract_suit: Optional[str] = None  # 'C', 'D', 'H', 'S', 'NT'
    contract_doubled: int = 0  # 0=no, 1=doubled, 2=redoubled
    declarer: Optional[str] = None  # 'N', 'S', 'E', 'W'
    dummy: Optional[str] = None  # 'N', 'S', 'E', 'W'

    # Play phase
    current_trick: List[Tuple[str, str]] = field(default_factory=list)  # [(position, card), ...]
    tricks_won: Dict[str, int] = field(default_factory=lambda: {'NS': 0, 'EW': 0})
    play_history: List[Tuple[str, str]] = field(default_factory=list)  # All cards played
    current_player: str = 'N'  # Current player to act
    opening_lead_done: bool = False

    # Game configuration
    difficulty: str = 'medium'  # 'easy', 'medium', 'hard'

    # Scoring (Rubber Bridge)
    score_ns: int = 0
    score_ew: int = 0
    game_ns: int = 0  # Games won by NS
    game_ew: int = 0  # Games won by EW

    def to_dict(self) -> dict:
        """Serialize game state for session storage"""
        return {
            'game_id': self.game_id,
            'phase': self.phase,
            'deal_data': self.deal_data,
            'dealer': self.dealer,
            'vulnerability': self.vulnerability,
            'auction': self.auction,
            'contract_level': self.contract_level,
            'contract_suit': self.contract_suit,
            'contract_doubled': self.contract_doubled,
            'declarer': self.declarer,
            'dummy': self.dummy,
            'current_trick': self.current_trick,
            'tricks_won': self.tricks_won,
            'play_history': self.play_history,
            'current_player': self.current_player,
            'opening_lead_done': self.opening_lead_done,
            'difficulty': self.difficulty,
            'score_ns': self.score_ns,
            'score_ew': self.score_ew,
            'game_ns': self.game_ns,
            'game_ew': self.game_ew,
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'GameState':
        """Deserialize game state from session"""
        return cls(**data)

    def is_bidding_complete(self) -> bool:
        """Check if bidding phase is finished (3 consecutive passes after a bid)"""
        if len(self.auction) < 4:
            return False

        # Check if last 3 are passes
        last_three = self.auction[-3:]
        if all(bid in ['Pass', 'PASS', 'P', 'p'] for bid in last_three):
            # Check if there's at least one non-pass bid before
            non_pass_bids = [b for b in self.auction[:-3]
                           if b not in ['Pass', 'PASS', 'P', 'p']]
            return len(non_pass_bids) > 0

        return False

    def get_legal_bids(self) -> List[str]:
        """Get list of legal bids for current auction state"""
        legal_bids = ['Pass']

        # If auction is empty or only passes, can start with any bid
        if not self.auction or all(b in ['Pass', 'PASS', 'P', 'p'] for b in self.auction):
            # Can bid any level from 1-7, any suit or NT
            for level in range(1, 8):
                for suit in ['C', 'D', 'H', 'S', 'NT']:
                    legal_bids.append(f'{level}{suit}')
            return legal_bids

        # Find last non-pass bid
        last_bid = None
        for bid in reversed(self.auction):
            if bid not in ['Pass', 'PASS', 'P', 'p', 'X', 'XX']:
                last_bid = bid
                break

        if not last_bid:
            # Only passes so far
            for level in range(1, 8):
                for suit in ['C', 'D', 'H', 'S', 'NT']:
                    legal_bids.append(f'{level}{suit}')
            return legal_bids

        # Extract level and suit from last bid
        try:
            last_level = int(last_bid[0])
            last_suit = last_bid[1:]

            # Define suit order (C < D < H < S < NT)
            suit_order = {'C': 0, 'D': 1, 'H': 2, 'S': 3, 'NT': 4}

            # Must bid higher
            for level in range(1, 8):
                for suit in ['C', 'D', 'H', 'S', 'NT']:
                    if level > last_level:
                        legal_bids.append(f'{level}{suit}')
                    elif level == last_level and suit_order.get(suit, 0) > suit_order.get(last_suit, 0):
                        legal_bids.append(f'{level}{suit}')

            # Can always double/redouble (simplified for now)
            # TODO: Add proper X/XX logic based on partnership

        except (ValueError, IndexError):
            pass

        return legal_bids

    def get_legal_plays(self, hand_cards: List[str]) -> List[str]:
        """
        Get legal cards to play from hand

        Args:
            hand_cards: List of cards in player's hand (e.g., ['SA', 'HK', 'D3'])

        Returns:
            List of legal cards to play
        """
        # If leading (empty trick), can play any card
        if not self.current_trick:
            return hand_cards

        # Must follow suit if possible
        led_suit = self.current_trick[0][1][0]  # First char of first card in trick
        cards_in_suit = [c for c in hand_cards if c[0] == led_suit]

        if cards_in_suit:
            return cards_in_suit
        else:
            # Can't follow suit, can play anything
            return hand_cards

    def advance_current_player(self):
        """Move to next player clockwise (N -> E -> S -> W -> N)"""
        player_order = {'N': 'E', 'E': 'S', 'S': 'W', 'W': 'N'}
        self.current_player = player_order[self.current_player]

    def advance_bidding(self, bid: str):
        """
        Apply a bid and advance to next player

        Args:
            bid: The bid to add (e.g., '1H', 'Pass', 'X', 'XX')
        """
        self.auction.append(bid)
        self.advance_current_player()

    def complete_trick(self, trump_suit: Optional[str] = None) -> str:
        """
        Determine winner of current trick

        Args:
            trump_suit: Trump suit for the contract ('C', 'D', 'H', 'S' or None for NT)

        Returns:
            Winner position ('N', 'S', 'E', 'W')
        """
        if len(self.current_trick) != 4:
            raise ValueError("Trick must have 4 cards")

        led_suit = self.current_trick[0][1][0]  # Suit of first card
        rank_order = {'2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7,
                     '8': 8, '9': 9, 'T': 10, 'J': 11, 'Q': 12, 'K': 13, 'A': 14}

        winner_idx = 0
        winner_rank = rank_order.get(self.current_trick[0][1][1], 0)

        for i, (position, card) in enumerate(self.current_trick[1:], 1):
            card_suit = card[0]
            card_rank = rank_order.get(card[1], 0)

            # Trump beats non-trump
            if trump_suit and card_suit == trump_suit and self.current_trick[winner_idx][1][0] != trump_suit:
                winner_idx = i
                winner_rank = card_rank
            # Higher trump beats lower trump
            elif trump_suit and card_suit == trump_suit and self.current_trick[winner_idx][1][0] == trump_suit:
                if card_rank > winner_rank:
                    winner_idx = i
                    winner_rank = card_rank
            # Higher card in led suit (if no trump played yet)
            elif card_suit == led_suit and self.current_trick[winner_idx][1][0] == led_suit:
                if card_rank > winner_rank:
                    winner_idx = i
                    winner_rank = card_rank

        winner = self.current_trick[winner_idx][0]

        # Award trick to partnership
        if winner in ['N', 'S']:
            self.tricks_won['NS'] += 1
        else:
            self.tricks_won['EW'] += 1

        # Move cards to history and clear trick
        self.play_history.extend(self.current_trick)
        self.current_trick = []

        # Winner leads next trick
        self.current_player = winner

        return winner

    def calculate_score(self) -> Dict[str, int]:
        """
        Calculate Rubber Bridge score for current contract

        Returns:
            Dict with 'NS' and 'EW' scores
        """
        if not self.contract_level or not self.declarer:
            return {'NS': 0, 'EW': 0}

        # Determine if declarer made contract
        declarer_pair = 'NS' if self.declarer in ['N', 'S'] else 'EW'
        defender_pair = 'EW' if declarer_pair == 'NS' else 'NS'

        tricks_needed = 6 + self.contract_level
        tricks_won = self.tricks_won[declarer_pair]

        if tricks_won >= tricks_needed:
            # Made contract
            return self._calculate_made_score(declarer_pair, tricks_won - tricks_needed)
        else:
            # Defeated
            return self._calculate_defeated_score(defender_pair, tricks_needed - tricks_won)

    def _calculate_made_score(self, declarer_pair: str, overtricks: int) -> Dict[str, int]:
        """Calculate score for made contract (simplified Rubber Bridge)"""
        scores = {'NS': 0, 'EW': 0}
        vulnerable = self._is_vulnerable(declarer_pair)

        # Basic trick score
        if self.contract_suit == 'NT':
            basic = 40 + (self.contract_level - 1) * 30
        elif self.contract_suit in ['H', 'S']:  # Majors
            basic = self.contract_level * 30
        else:  # Minors
            basic = self.contract_level * 20

        # Doubled/redoubled
        if self.contract_doubled == 1:
            basic *= 2
        elif self.contract_doubled == 2:
            basic *= 4

        # Overtricks
        overtrick_value = 0
        if self.contract_doubled == 0:
            # Normal overtricks
            if self.contract_suit in ['H', 'S', 'NT']:
                overtrick_value = overtricks * 30
            else:
                overtrick_value = overtricks * 20
        else:
            # Doubled overtricks (100/200 per trick)
            overtrick_value = overtricks * (200 if vulnerable else 100)

        # Bonuses
        bonus = 0
        if basic >= 100:  # Game
            bonus += 500 if vulnerable else 300
        else:  # Part score
            bonus += 50

        if self.contract_doubled >= 1:  # Doubled/redoubled bonus
            bonus += 50

        total = basic + overtrick_value + bonus
        scores[declarer_pair] = total

        return scores

    def _calculate_defeated_score(self, defender_pair: str, undertricks: int) -> Dict[str, int]:
        """Calculate score for defeated contract"""
        scores = {'NS': 0, 'EW': 0}
        declarer_pair = 'EW' if defender_pair == 'NS' else 'NS'
        vulnerable = self._is_vulnerable(declarer_pair)

        # Undertrick penalties (simplified)
        if self.contract_doubled == 0:
            penalty = undertricks * (100 if vulnerable else 50)
        else:
            # Doubled penalties (more complex, simplified here)
            penalty = undertricks * (300 if vulnerable else 150)

        scores[defender_pair] = penalty

        return scores

    def _is_vulnerable(self, pair: str) -> bool:
        """Check if pair is vulnerable"""
        if self.vulnerability == 'Both':
            return True
        elif self.vulnerability == pair:
            return True
        return False
