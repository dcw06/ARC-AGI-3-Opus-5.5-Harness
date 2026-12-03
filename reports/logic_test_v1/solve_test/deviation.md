# One change from the plan, made while the calls were being sent

**What changed.** The input `whole_level_max` (the whole level at maximum effort) was stopped at
2026-11-30T03:56Z, after 24 of its 48 trials had been sent once. Its other 24 trials were never sent and none of
its trials was sent a second time. The other three inputs go on exactly as planned.

**Why.** None of the 24 calls returned a list of actions:

- 16 were still running at the 780-second limit of a call and were cut off;
- 8 were refused by the model's safety filter, between 344 and 763 seconds into the call.

The limit of a call cannot be raised without editing the test's code, which is frozen until the sends end. Sending
the remaining 24 trials and the re-sends the plan allows (up to 120 more calls of about 13 minutes each) would have
used the account's allowance and returned nothing.

**What the decision was based on.** Only on whether calls came back. No list of actions had been played on a game
when the input was stopped.

**What it means for the result.** The comparison "whole_level_max with whole_level" was not measured. The scoring
tool counts every trial of this input as "no reply" and will print a verdict for that comparison from the frozen
rule; that verdict says nothing about maximum effort and is not to be reported as a finding. The other two
comparisons are unaffected.

**How it was done.** The sender was stopped with the four calls then in flight (two of this input, two of the
others; none had returned, none is in `replies.jsonl`). It was started again with
`--arms as_now,whole_level,whole_level_no_notes`, an option the frozen script already had. The script and the
frozen requests were not edited. `replies.jsonl` as it stood at the stop is kept in
`.cache/logic_test_v1/replies-at-stop-20261130T0400Z.jsonl`; the first sender's log is
`.cache/logic_test_v1/send.log`, the second's `.cache/logic_test_v1/send-2.log`.

## Where the calls ran

The plan does not name an account. The first send of every trial (177 calls, the 24 maximum-effort ones included)
ran on one subscription. When that subscription came close to its usage limit (2026-11-30T05:42Z), the re-sends
of the 24 trials still without a list (39 calls, unchanged requests) ran on a second subscription. Every call used
claude-opus-5-5 through CLI 2.1.318; each row of `replies.jsonl` names the token file it used.

## How it ended

144 trials of the three inputs: 129 returned a list, 15 returned none after three sends each (12 were refused by
the safety filter on all three sends, 2 were cut off at the time limit once and refused twice, 1 was cut off on
all three). By input: `as_now` 1, `whole_level` 9,
`whole_level_no_notes` 5. By position: tr87 level 3 (second run) 6, wa30 level 7 (second run) 5, sk48 level 4
(second run) 3, su15 level 5 (scored run) 1. They count as not solved, as the plan says.
