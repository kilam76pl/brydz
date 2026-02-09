"""
Player model - represents a player (human or AI) in the game
"""
from typing import List, Optional
from dataclasses import dataclass


@dataclass
class Player:
    """
    Represents a player in the bridge game

    Each player has a position (N/S/E/W), can be human or AI,
    and holds a hand of cards
    """

    position: str  # 'N', 'S', 'E', 'W'
    is_human: bool  # True for South (user), False for AI
    name: str  # Player name
    hand: List[str]  # Cards in hand (e.g., ['SA', 'HK', 'D3', ...])

    def __post_init__(self):
        """Validate player data after initialization"""
        if self.position not in ['N', 'S', 'E', 'W']:
            raise ValueError(f"Invalid position: {self.position}")

        if not self.name:
            self.name = f"Player {self.position}"

    def has_card(self, card: str) -> bool:
        """
        Check if player has a specific card

        Args:
            card: Card code (e.g., 'SA', 'HK')

        Returns:
            True if card is in hand
        """
        return card in self.hand

    def remove_card(self, card: str) -> bool:
        """
        Remove a card from player's hand

        Args:
            card: Card code to remove

        Returns:
            True if card was removed, False if not found
        """
        if card in self.hand:
            self.hand.remove(card)
            return True
        return False

    def get_cards_by_suit(self, suit: str) -> List[str]:
        """
        Get all cards of a specific suit

        Args:
            suit: Suit character ('S', 'H', 'D', 'C')

        Returns:
            List of cards in that suit
        """
        return [card for card in self.hand if card[0] == suit]

    def count_hcp(self) -> int:
        """
        Count High Card Points in hand

        A=4, K=3, Q=2, J=1

        Returns:
            Total HCP
        """
        hcp_values = {'A': 4, 'K': 3, 'Q': 2, 'J': 1}
        total = 0

        for card in self.hand:
            if len(card) >= 2:
                rank = card[1]
                total += hcp_values.get(rank, 0)

        return total

    def get_hand_shape(self) -> List[int]:
        """
        Get distribution of hand (number of cards in each suit)

        Returns:
            List of [spades, hearts, diamonds, clubs] counts
        """
        spades = len(self.get_cards_by_suit('S'))
        hearts = len(self.get_cards_by_suit('H'))
        diamonds = len(self.get_cards_by_suit('D'))
        clubs = len(self.get_cards_by_suit('C'))

        return [spades, hearts, diamonds, clubs]

    def sort_hand(self):
        """Sort hand by suit and rank (standard bridge order)"""
        # Suit order: S > H > D > C
        suit_order = {'S': 0, 'H': 1, 'D': 2, 'C': 3}
        # Rank order: A > K > Q > J > T > 9 > ... > 2
        rank_order = {'A': 0, 'K': 1, 'Q': 2, 'J': 3, 'T': 4,
                     '9': 5, '8': 6, '7': 7, '6': 8, '5': 9,
                     '4': 10, '3': 11, '2': 12}

        def card_sort_key(card: str):
            if len(card) >= 2:
                suit = card[0]
                rank = card[1]
                return (suit_order.get(suit, 99), rank_order.get(rank, 99))
            return (99, 99)

        self.hand.sort(key=card_sort_key)

    def to_dict(self) -> dict:
        """Serialize player for storage"""
        return {
            'position': self.position,
            'is_human': self.is_human,
            'name': self.name,
            'hand': self.hand
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Player':
        """Deserialize player from storage"""
        return cls(**data)

    def __str__(self) -> str:
        """String representation of player"""
        player_type = "Human" if self.is_human else "AI"
        hcp = self.count_hcp()
        shape = self.get_hand_shape()
        return f"{self.name} ({self.position}, {player_type}): {len(self.hand)} cards, {hcp} HCP, shape {'-'.join(map(str, shape))}"


def create_players(deal_data: dict) -> List[Player]:
    """
    Create Player objects from deal data

    Args:
        deal_data: Dict with hands for each position

    Returns:
        List of 4 Player objects
    """
    players = []

    for position in ['N', 'E', 'S', 'W']:
        is_human = (position == 'S')  # South is human player
        hand = deal_data.get(position, [])

        player = Player(
            position=position,
            is_human=is_human,
            name=f"{get_position_name(position)}",
            hand=hand
        )

        player.sort_hand()
        players.append(player)

    return players


def get_position_name(position: str) -> str:
    """Get friendly name for position"""
    names = {
        'N': 'North',
        'S': 'South (You)',
        'E': 'East',
        'W': 'West'
    }
    return names.get(position, position)


def get_partner(position: str) -> str:
    """Get partner position"""
    partners = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}
    return partners.get(position, '')


def get_partnership(position: str) -> str:
    """Get partnership name (NS or EW)"""
    if position in ['N', 'S']:
        return 'NS'
    else:
        return 'EW'
