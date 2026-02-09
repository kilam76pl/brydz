"""
Deal generator - creates random bridge deals
"""
import random
from typing import Dict, List, Optional


class DealGenerator:
    """Generates random bridge deals (distribution of 52 cards to 4 players)"""

    def __init__(self):
        self.suits = ['S', 'H', 'D', 'C']
        self.ranks = ['A', 'K', 'Q', 'J', 'T', '9', '8', '7', '6', '5', '4', '3', '2']

    def generate_deal(
        self,
        dealer: str = 'N',
        vulnerability: str = '',
        min_hcp: Optional[int] = None,
        position: str = 'S'
    ) -> Dict:
        """
        Generate a random bridge deal

        Args:
            dealer: Dealer position ('N', 'S', 'E', 'W')
            vulnerability: Vulnerability ('', 'NS', 'EW', 'Both')
            min_hcp: Minimum HCP for specified position (None for no minimum)
            position: Position to enforce min_hcp for (default 'S' for South/human)

        Returns:
            Dict with deal information:
            {
                'dealer': 'N',
                'vulnerability': '',
                'hands': {
                    'N': ['SA', 'SK', ...],
                    'S': [...],
                    'E': [...],
                    'W': [...]
                }
            }
        """
        max_attempts = 1000
        attempt = 0

        while attempt < max_attempts:
            hands = self._deal_cards()

            # Check HCP constraint if specified
            if min_hcp is not None:
                if self._count_hcp(hands[position]) < min_hcp:
                    attempt += 1
                    continue

            # Valid deal found
            return {
                'dealer': dealer,
                'vulnerability': vulnerability,
                'hands': hands
            }

        # If couldn't generate deal with constraints, return without constraint
        hands = self._deal_cards()
        return {
            'dealer': dealer,
            'vulnerability': vulnerability,
            'hands': hands
        }

    def _deal_cards(self) -> Dict[str, List[str]]:
        """Deal 52 cards randomly to 4 players"""

        # Create deck
        deck = []
        for suit in self.suits:
            for rank in self.ranks:
                deck.append(f"{suit}{rank}")

        # Shuffle
        random.shuffle(deck)

        # Distribute 13 cards to each player
        hands = {
            'N': sorted(deck[0:13], key=self._card_sort_key),
            'E': sorted(deck[13:26], key=self._card_sort_key),
            'S': sorted(deck[26:39], key=self._card_sort_key),
            'W': sorted(deck[39:52], key=self._card_sort_key)
        }

        return hands

    def _card_sort_key(self, card: str):
        """Sort key for cards (by suit then rank)"""
        suit_order = {'S': 0, 'H': 1, 'D': 2, 'C': 3}
        rank_order = {'A': 0, 'K': 1, 'Q': 2, 'J': 3, 'T': 4,
                     '9': 5, '8': 6, '7': 7, '6': 8, '5': 9,
                     '4': 10, '3': 11, '2': 12}

        if len(card) >= 2:
            suit = card[0]
            rank = card[1]
            return (suit_order.get(suit, 99), rank_order.get(rank, 99))
        return (99, 99)

    def _count_hcp(self, hand: List[str]) -> int:
        """Count High Card Points in a hand (A=4, K=3, Q=2, J=1)"""
        hcp_values = {'A': 4, 'K': 3, 'Q': 2, 'J': 1}
        total = 0

        for card in hand:
            if len(card) >= 2:
                rank = card[1]
                total += hcp_values.get(rank, 0)

        return total

    def generate_deal_with_shape(
        self,
        dealer: str = 'N',
        vulnerability: str = '',
        min_suit_length: int = 5,
        position: str = 'S'
    ) -> Dict:
        """
        Generate a deal where specified position has at least one suit
        of minimum length

        Args:
            dealer: Dealer position
            vulnerability: Vulnerability
            min_suit_length: Minimum cards in at least one suit
            position: Position to enforce constraint

        Returns:
            Deal dict
        """
        max_attempts = 1000
        attempt = 0

        while attempt < max_attempts:
            hands = self._deal_cards()
            hand = hands[position]

            # Check if any suit has minimum length
            for suit in self.suits:
                suit_cards = [c for c in hand if c[0] == suit]
                if len(suit_cards) >= min_suit_length:
                    return {
                        'dealer': dealer,
                        'vulnerability': vulnerability,
                        'hands': hands
                    }

            attempt += 1

        # Return any deal if can't meet constraint
        hands = self._deal_cards()
        return {
            'dealer': dealer,
            'vulnerability': vulnerability,
            'hands': hands
        }

    def format_deal_pbn(self, deal: Dict) -> str:
        """
        Format deal in PBN notation

        Args:
            deal: Deal dict from generate_deal()

        Returns:
            PBN string (e.g., "N:AK32.Q54.876.AK2 ...")
        """
        dealer = deal['dealer']
        hands = deal['hands']

        # Order: N E S W starting from dealer
        positions = ['N', 'E', 'S', 'W']
        dealer_idx = positions.index(dealer)
        ordered_positions = positions[dealer_idx:] + positions[:dealer_idx]

        hand_strings = []
        for pos in ordered_positions:
            hand = hands[pos]
            # Group by suit
            spades = [c[1] for c in hand if c[0] == 'S']
            hearts = [c[1] for c in hand if c[0] == 'H']
            diamonds = [c[1] for c in hand if c[0] == 'D']
            clubs = [c[1] for c in hand if c[0] == 'C']

            # Format as S.H.D.C
            hand_str = '.'.join([
                ''.join(spades) if spades else '',
                ''.join(hearts) if hearts else '',
                ''.join(diamonds) if diamonds else '',
                ''.join(clubs) if clubs else ''
            ])
            hand_strings.append(hand_str)

        return f"{dealer}:" + ' '.join(hand_strings)

    def format_hand_display(self, hand: List[str]) -> str:
        """
        Format a hand for readable display

        Args:
            hand: List of cards

        Returns:
            Formatted string with suits separated
        """
        lines = []

        for suit in ['S', 'H', 'D', 'C']:
            suit_cards = [c[1] for c in hand if c[0] == suit]
            suit_symbol = {'S': '♠', 'H': '♥', 'D': '♦', 'C': '♣'}[suit]
            card_str = ' '.join(suit_cards) if suit_cards else '—'
            lines.append(f"{suit_symbol} {card_str}")

        return '\n'.join(lines)


# Convenience function for easy access
def generate_random_deal(dealer: str = 'N', vulnerability: str = '') -> Dict:
    """
    Generate a completely random deal

    Args:
        dealer: Dealer position
        vulnerability: Vulnerability string

    Returns:
        Deal dictionary
    """
    generator = DealGenerator()
    return generator.generate_deal(dealer, vulnerability)
