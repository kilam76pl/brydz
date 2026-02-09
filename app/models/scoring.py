"""
Scoring utilities for Rubber Bridge
"""
from typing import Dict, Tuple, Optional


class RubberBridgeScorer:
    """
    Rubber Bridge scoring calculator

    Implements traditional rubber bridge scoring with games,
    part-scores, bonuses, and penalties
    """

    def __init__(self):
        # Trick values
        self.trick_values = {
            'C': 20,   # Clubs per trick
            'D': 20,   # Diamonds per trick
            'H': 30,   # Hearts per trick
            'S': 30,   # Spades per trick
            'NT': 30,  # No Trump (first trick 40, rest 30)
        }

    def calculate_contract_score(
        self,
        level: int,
        suit: str,
        doubled: int,
        declarer_pair: str,
        tricks_won: int,
        vulnerability: str
    ) -> Dict[str, int]:
        """
        Calculate complete score for a contract

        Args:
            level: Contract level (1-7)
            suit: Trump suit ('C', 'D', 'H', 'S', 'NT')
            doubled: 0=no, 1=doubled, 2=redoubled
            declarer_pair: 'NS' or 'EW'
            tricks_won: Number of tricks taken by declarer
            vulnerability: '', 'NS', 'EW', or 'Both'

        Returns:
            Dict with 'NS' and 'EW' scores
        """
        scores = {'NS': 0, 'EW': 0}
        defender_pair = 'EW' if declarer_pair == 'NS' else 'NS'

        tricks_needed = 6 + level
        made = tricks_won >= tricks_needed

        if made:
            overtricks = tricks_won - tricks_needed
            scores[declarer_pair] = self._calculate_made_score(
                level, suit, doubled, overtricks,
                self._is_vulnerable(declarer_pair, vulnerability)
            )
        else:
            undertricks = tricks_needed - tricks_won
            scores[defender_pair] = self._calculate_defeated_score(
                undertricks, doubled,
                self._is_vulnerable(declarer_pair, vulnerability)
            )

        return scores

    def _calculate_made_score(
        self,
        level: int,
        suit: str,
        doubled: int,
        overtricks: int,
        vulnerable: bool
    ) -> int:
        """Calculate score for making a contract"""

        # Basic trick score (below the line)
        if suit == 'NT':
            basic = 40 + (level - 1) * 30  # First trick 40, rest 30
        else:
            basic = level * self.trick_values.get(suit, 20)

        # Apply doubling
        if doubled == 1:
            basic *= 2
        elif doubled == 2:
            basic *= 4

        # Overtrick score (above the line)
        overtrick_score = 0
        if doubled == 0:
            # Undoubled overtricks
            if suit == 'NT':
                overtrick_score = overtricks * 30
            else:
                overtrick_score = overtricks * self.trick_values.get(suit, 20)
        elif doubled == 1:
            # Doubled overtricks
            overtrick_score = overtricks * (200 if vulnerable else 100)
        elif doubled == 2:
            # Redoubled overtricks
            overtrick_score = overtricks * (400 if vulnerable else 200)

        # Game bonus
        game_bonus = 0
        if basic >= 100:  # Game
            game_bonus = 500 if vulnerable else 300
        else:  # Part-score
            game_bonus = 50

        # Slam bonuses
        slam_bonus = 0
        if level == 6:  # Small slam
            slam_bonus = 750 if vulnerable else 500
        elif level == 7:  # Grand slam
            slam_bonus = 1500 if vulnerable else 1000

        # Double/redouble bonus
        double_bonus = 0
        if doubled >= 1:
            double_bonus = 50 * doubled

        total = basic + overtrick_score + game_bonus + slam_bonus + double_bonus

        return total

    def _calculate_defeated_score(
        self,
        undertricks: int,
        doubled: int,
        vulnerable: bool
    ) -> int:
        """Calculate penalty score for defeated contract"""

        if doubled == 0:
            # Undoubled penalties
            penalty_per_trick = 100 if vulnerable else 50
            return undertricks * penalty_per_trick

        elif doubled == 1:
            # Doubled penalties (progressive)
            if vulnerable:
                # First undertrick: 200, subsequent: 300 each
                if undertricks == 1:
                    return 200
                else:
                    return 200 + (undertricks - 1) * 300
            else:
                # First undertrick: 100, 2nd-3rd: 200 each, rest: 300
                if undertricks == 1:
                    return 100
                elif undertricks <= 3:
                    return 100 + (undertricks - 1) * 200
                else:
                    return 100 + 2 * 200 + (undertricks - 3) * 300

        elif doubled == 2:
            # Redoubled: double the doubled penalties
            doubled_score = self._calculate_defeated_score(undertricks, 1, vulnerable)
            return doubled_score * 2

        return 0

    def _is_vulnerable(self, pair: str, vulnerability: str) -> bool:
        """Check if pair is vulnerable"""
        if vulnerability == 'Both':
            return True
        elif vulnerability == pair:
            return True
        return False

    def format_contract_string(
        self,
        level: int,
        suit: str,
        doubled: int,
        declarer: str
    ) -> str:
        """
        Format contract for display

        Args:
            level: Contract level
            suit: Trump suit
            doubled: Doubling status
            declarer: Declarer position

        Returns:
            Formatted string (e.g., "3NT by N", "4H X by S")
        """
        double_str = ''
        if doubled == 1:
            double_str = ' X'
        elif doubled == 2:
            double_str = ' XX'

        return f"{level}{suit}{double_str} by {declarer}"

    def format_result_string(
        self,
        level: int,
        tricks_won: int
    ) -> str:
        """
        Format result for display

        Args:
            level: Contract level
            tricks_won: Tricks taken by declarer

        Returns:
            Formatted string (e.g., "=", "+1", "-2")
        """
        tricks_needed = 6 + level
        diff = tricks_won - tricks_needed

        if diff == 0:
            return "="
        elif diff > 0:
            return f"+{diff}"
        else:
            return str(diff)


def determine_vulnerability(deal_number: int) -> str:
    """
    Determine vulnerability based on deal number (for rubber/tournament)

    Args:
        deal_number: Board/deal number (1-based)

    Returns:
        Vulnerability string: '', 'NS', 'EW', or 'Both'
    """
    # Standard tournament vulnerability cycle (16 boards)
    vuln_cycle = [
        '',      # 1
        'NS',    # 2
        'EW',    # 3
        'Both',  # 4
        'NS',    # 5
        'EW',    # 6
        'Both',  # 7
        '',      # 8
        'EW',    # 9
        'Both',  # 10
        '',      # 11
        'NS',    # 12
        'Both',  # 13
        '',      # 14
        'NS',    # 15
        'EW',    # 16
    ]

    index = ((deal_number - 1) % 16)
    return vuln_cycle[index]


def determine_dealer(deal_number: int) -> str:
    """
    Determine dealer based on deal number

    Args:
        deal_number: Board/deal number (1-based)

    Returns:
        Dealer position: 'N', 'E', 'S', or 'W'
    """
    dealer_cycle = ['N', 'E', 'S', 'W']
    index = (deal_number - 1) % 4
    return dealer_cycle[index]
