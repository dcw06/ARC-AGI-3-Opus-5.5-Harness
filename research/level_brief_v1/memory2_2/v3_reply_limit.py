"""How long the controller waits for a reply: longer for the rest of a game once replies time out.

A game starts at the configured limit (240 seconds). The first reply in the game that does not arrive in time
raises the limit to 10 minutes and the second raises it to 15, where it stays for every later move and level.
Only a reply lost to the limit counts. A usage limit, a login or network error or an unusable reply does not.

The request is sent again unchanged and never mentions the limit, so what the model is shown is the same as
without this rule. The limit in force and the count so far are logged in the record of every call.
"""
import json
from pathlib import Path

from research.claude_arc_v1.backends import DEADLINE, ClaudeCodeBackend
from research.claude_arc_v1.transport import TransportFailure

LONGER = (600, 900)     # seconds, after the first and the second reply lost to the limit


def timeouts_in(folder):
    """Replies lost to the limit in one part of a game. A continued game repeats its earlier moves without
    calling the model, so the log of each part holds only its own."""
    count = 0
    with (Path(folder) / 'events.jsonl').open('rb') as log:
        for line in log:
            if not line.endswith(b'\n'):
                break           # a run that was cut off can end in the middle of a line
            if DEADLINE.encode() in line:
                event = json.loads(line)
                count += (event['kind'] in ('model_failed_retrying', 'game_failed')
                          and event['error'].startswith(DEADLINE))
    return count


class Backend(ClaudeCodeBackend):
    """One backend for one game. earlier: the folders of the parts already played, when a game is continued."""

    def __init__(self, config, budget, *, earlier=(), **options):
        # The count belongs to a game, and ARC closes a live scorecard after 15 minutes without an action.
        if config.mode != 'online' or len(config.games) != 1:
            raise ValueError('The longer reply limits are for one local game at a time')
        self.limits = (config.request_timeout_seconds, *LONGER)
        if list(self.limits) != sorted(set(self.limits)):
            raise ValueError('Each reply limit must be longer than the one before')
        self.timeouts = sum(timeouts_in(folder) for folder in earlier)
        super().__init__(config, budget, timeout=lambda: self.limit, **options)

    @property
    def limit(self):
        return self.limits[min(self.timeouts, len(self.limits) - 1)]

    def complete(self, request, schema=None, timeout=None, effort=None):
        if timeout is not None:     # a call that brings its own limit is outside the rule
            return super().complete(request, schema=schema, timeout=timeout, effort=effort)
        limit, before = self.limit, self.last_record
        try:
            return super().complete(request, schema=schema, effort=effort)
        except TransportFailure as exc:
            self.timeouts += str(exc).startswith(DEADLINE)
            raise
        finally:
            if self.last_record is not before:
                self.last_record.update(reply_limit_seconds=limit, replies_timed_out=self.timeouts)
