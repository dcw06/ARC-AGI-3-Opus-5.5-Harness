"""Variation detection and shared text helpers."""
from collections import deque
import re
import unicodedata

import numpy as np

from .alternatives import bounds, crop, pixels, view


def text(value, limit=160):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= limit


def wording(statement):
    """Ignore cosmetic edits without losing signs, operators or word boundaries."""
    normalized = unicodedata.normalize('NFKC', statement).casefold()
    return tuple(re.findall(r'\w+|!=|[+*/=<>%≠≤≥^-]', normalized)) or (normalized.strip(),)


class Variations:
    """Discover repeatedly edited small regions.

    Count seen combinations of just those regions. A cursor, a counter or a
    change elsewhere need not imply another option has actually been tried.
    """
    def __init__(self):
        self.boards = deque(maxlen=128)
        self.regions = {}
        self.streak = None
        self.cue = None

    def observe(self, n, before, key, after):
        self.cue = None
        if before.ndim != 2 or before.shape != after.shape or not before.size:
            self.__init__()
            return
        a, b = view(before), view(after)
        box = bounds(a != b)
        if not self.boards:
            self.boards.append((n-1, a))
        self.boards.append((n, b))
        if np.count_nonzero(a != b) > a.size // 2:
            self.__init__()
            return
        if not box or crop(a, box).size > min(100, a.size // 8):
            self.streak = None
            return
        # A repeated local edit at a fixed site, with three distinct values.
        # Exclude ordinary translations that change a different box each time.
        patch = tuple(pixels(crop(b, box)))
        old = tuple(pixels(crop(a, box)))
        if not self.streak or self.streak[:2] != (box, key):
            self.streak = (box, key, {old: n-1})
        seen = self.streak[2]
        if len(seen) < 12:
            seen.setdefault(patch, n)
        if len(seen) >= 3 and box not in self.regions and len(self.regions) < 12:
            x, y, u, v = box
            if not any(i <= u and x <= p and j <= v and y <= q for i, j, p, q in self.regions):
                self.regions[box] = {}
        if box in self.regions:
            options = self.regions[box]
            for value, first in seen.items():
                if len(options) < 12:
                    options.setdefault(value, first)
        if not self.regions:
            return

        def values(board):
            return tuple(tuple(pixels(crop(board, area))) for area in self.regions)

        now = values(b)
        prior = [values(board) for _, board in list(self.boards)[:-1]]
        if now not in prior or any(value not in choices for value, choices in zip(now, self.regions.values())):
            return
        # Only prompt on returning to a combination after an actual edit.
        if values(a) == now:
            return
        counts = []
        room = 2100 // len(self.regions)
        for i, (area, options) in enumerate(self.regions.items()):
            tried = {row[i] for row in prior if row[:i] == now[:i] and row[i+1:] == now[i+1:]}
            tried.add(now[i])
            untested = [(v, first) for v, first in options.items() if v not in tried]
            item = dict(box=area, seen=len(options), unseen_in_combination=len(untested))
            if untested:
                limit = max(1, room // (len(untested[0][0]) * (len(untested[0][0][0])+1) + 10))
                item['examples'] = {f'o{first}': '/'.join(v) for v, first in untested[:limit]}
            counts.append(item)
        self.cue = dict(repeated_combination=counts, since=f'o{self.boards[0][0]}')

    def prompt(self, body):
        if self.cue:
            body['evidence']['variations'] = self.cue
            body['procedure'].append(
                'These small regions have shown this combination before, ignoring simple edge bars. Counts '
                'compare only the listed boxes since the stated board. Other conditions may differ. Check the '
                'examples (pixel rows separated by /), including orientation. Consider holding the others fixed and varying a neglected '
                'region before discarding the broader hypothesis. Observed options need not be exhaustive.')
