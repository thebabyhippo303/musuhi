# Scoring guide: radio messages of a four-player online co-op game

You will score short radio messages. Four players, each on its own computer, play one online co-op adventure game together. Each player sees only its own screen. The radio is their only shared channel. The players' characters are called Green, Red, Blue and Purple; the computers are called the laptop, the mini PC, Windows PC 1 and Windows PC 2. The messages are shuffled, and the signatures have been removed. Score each message on its own, as written. Do not try to work out who wrote it.

For every message give seven marks, each 0 or 1. A message can have several marks, or none.

- `report`: the sender states what its own screen shows now, where its own character is, or what its own action just did.
- `direct`: the sender tells one or more other players what to do: an instruction, an assignment of places or roles, a route for someone else, a call to start, stop or wait.
- `teach`: the sender explains a control or a rule for the others to use: which key does what, how a mechanic of the game or of the tools works.
- `ask`: the sender asks another player a question or asks for help.
- `correct_other`: the sender says that something another player said, did or planned is wrong, did not work, or does not match what the sender sees.
- `correct_self`: the sender corrects its own earlier statement, or says that it made a mistake.
- `limit`: the sender states a limit of its own evidence or knowledge: one sample only, did not see it, cannot confirm, not proven, does not show the cause.

Rules:
- Mark only what the message itself says. No guessing from context you do not have.
- Announcing one's own next move ("I'll go north") is not `direct` and not `report`; it gets no mark unless another mark also applies.
- Cheering, greetings and thanks get no mark.
- `teach` is about how something works in general; `direct` is about what a player should do now. A message can be both.

Output: one JSON object in the file `scores.json`, with every message ID as a key, in this exact shape:
{"X001": {"report": 1, "direct": 0, "teach": 0, "ask": 0, "correct_other": 0, "correct_self": 0, "limit": 0}, ...}
