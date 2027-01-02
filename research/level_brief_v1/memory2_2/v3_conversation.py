"""One conversation with the model per level, so its own reasoning stays in view from move to move.

Without this every move is a separate call: the model sees the board, the last moves and its written notes, and
what it thought is gone. Here the first move on a level sends the usual full request and each later one continues
that conversation, sending only what is new or changed.

The player is untouched. It builds the same full request every move, and that request is what the log holds under
model_entered. This backend sits below it, works out the changes and records the text it really sent.

A new conversation, opened with the full request and its notes, begins when
  - a level begins,
  - the last call brought no reply (timeout, network or usage error, refusal), or
  - the conversation has grown past LIMIT, or the program has shortened it by itself.
"""
import json
import tempfile
import uuid

from . import v3_reply_limit

WINDOW = 1_000_000      # tokens the model can hold
LIMIT = 800_000         # start again after this many
MOST = 900_000          # max_input_tokens for a run: room for one more message and reply, still inside the window
NOTE = ('This continues the same level. Only what is new or changed since the previous message is given. Everything '
        'else in evidence, output_contract and procedure stands as last given, except the parts named in withdrawn, '
        'which no longer apply, nor do instructions about them. evidence.history holds only the new transitions. '
        'Reply with one JSON object as before.')
PARTS = ('evidence', 'output_contract', 'procedure')


def changes(old, new):
    """What the request `new` holds that `old` did not, word for word, and the names of the parts that are gone."""
    short, withdrawn = {'continues': NOTE}, []
    for part in ('evidence', 'output_contract'):
        a, b = old[part], new[part]
        short[part] = {k: v for k, v in b.items() if k not in a or a[k] != v}
        withdrawn += [f'{part}.{k}' for k in a if k not in b]
    known = {row['transition_id'] for row in old['evidence']['history']}
    short['evidence']['history'] = [r for r in new['evidence']['history'] if r['transition_id'] not in known]
    short['procedure'] = [line for line in new['procedure'] if line not in old['procedure']]
    if withdrawn:
        short['withdrawn'] = withdrawn
    short.update({k: v for k, v in new.items() if k not in PARTS})      # why the previous reply was rejected
    return {k: v for k, v in short.items() if v}


def held_after(usage):
    """Tokens in the conversation once this reply is in it. A call can hold several requests: the last one counts."""
    last = (usage.get('iterations') or [usage])[-1]
    return sum(int(last.get(k) or 0) for k in (
        'input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens', 'output_tokens'))


class Conversation:
    def __init__(self, level, system):
        self.level, self.system = level, system
        self.id, self.turns, self.tokens, self.last = str(uuid.uuid4()), 0, 0, None
        # The program finds a session by the folder it was started in. Empty: no project files or memory to read.
        self.folder = tempfile.TemporaryDirectory(prefix='claude-arc-level-')


class Backend(v3_reply_limit.Backend):
    """One backend for one game, with the reply limits of Memory.2.1."""

    def __init__(self, config, budget, **options):
        if config.max_input_tokens != MOST:
            raise ValueError('Conversations need max_input_tokens = %d' % MOST)
        super().__init__(config, budget, **options)
        self.program, self.runner = self.runner, self.run
        self.talk, self.sending = None, None

    def complete(self, request, schema=None, timeout=None, effort=None):
        if schema is not None or timeout is not None or effort is not None:     # not an ordinary move
            return super().complete(request, schema=schema, timeout=timeout, effort=effort)
        system, user = request['messages']
        body = json.loads(user['content'])
        level, talk = body['evidence']['current']['levels_completed'] + 1, self.talk
        if talk is None or (talk.level, talk.system) != (level, system['content']) or talk.tokens > LIMIT:
            talk = Conversation(level, system['content'])
        text = user['content'] if talk.last is None else json.dumps(
            changes(talk.last, body), separators=(',', ':'), allow_nan=False)
        before, self.talk, self.sending = self.last_record, None, talk      # without a reply the conversation is over
        facts = dict(id=talk.id, level=level, turn=talk.turns + 1, sent_characters=len(text))
        if talk.last is not None:
            facts['sent'] = text
        try:
            result = super().complete({**request, 'messages': [system, {**user, 'content': text}]})
            facts['tokens'] = held = held_after(self.last_record['usage'])
            if held < talk.tokens:
                facts['shortened'] = True
            else:
                talk.turns, talk.tokens, talk.last, self.talk = talk.turns + 1, held, body, talk
            return result
        finally:
            self.sending = None
            if self.last_record is not before:
                self.last_record['conversation'] = facts

    def run(self, argv, text, env, cwd, timeout):
        """The call to the program: kept as a session, in the level's own folder, with its prompt cache on."""
        talk = self.sending
        if talk is None or '--no-session-persistence' not in argv:      # also the check of the program's version
            return self.program(argv, text, env, cwd, timeout)
        at = argv.index('--no-session-persistence')
        session = ['--resume', talk.id] if talk.turns else ['--session-id', talk.id]
        argv = [*argv[:at], *session, '--autocompact', str(WINDOW), *argv[at+1:]]
        env = {k: v for k, v in env.items() if k != 'DISABLE_PROMPT_CACHING'}
        return self.program(argv, text, env, talk.folder.name, timeout)
