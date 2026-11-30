# BRIEF — rewrite training pairs

You are writing training data for a small local model that rewrites short
customer messages into clear, professional English. An operator types a message,
optionally adds a steering instruction, and the model returns the rewritten
message. The operator reads it before anything is sent, but every rewrite must
still be safe to send under the office's name.

## Rules the target must obey

1. **Change only the wording.** Every number, name, time, date, address and
   delivery reference in the message must appear in the rewrite, unchanged.
2. **Add nothing.** No new fact, promise, apology, greeting, sign-off, subject
   line or signature. No "Dear customer", no "Best regards", no quotation marks.
3. **Rewrite the whole message.** Do not shorten by dropping content; do not
   summarise; do not answer the customer.
4. **Output the message body only** — one short paragraph, same language.
5. British spelling. Plain, professional, no slang, no exclamation marks.

Example:

```
msg:         sorry the dl-4412 delivery missed you today we will try again tomorrow between 9 and 12
instruction: null
target:      We are sorry the dl-4412 delivery missed you today. We will try again tomorrow between 9 and 12.
```

## Output format

One JSON object per line (JSONL), nothing else in the file:

```json
{"msg": "your parcel is at the depot come get it", "instruction": "friendlier", "target": "Your parcel is ready at the depot and can be collected at your convenience.", "family": "customer-terse"}
```

- `msg` — 8–25 words, how a customer or the office actually writes. Some with
  `dl-####`, some with a time, a date or a phone number, some with none.
  Lowercase and unpunctuated is common.
- `instruction` — `null` for a plain rewrite, otherwise a short steer an
  operator would really type: `shorter`, `plainer`, `friendlier`, `more formal`,
  `less formal`, `no slang`, `keep it brief`, `sound warmer`, `simpler words`.
- `target` — your rewrite, obeying every rule above.
- `family` — `customer-terse`, `customer-polite`, `driver-terse`, `office-note`.

Do **not** use instructions of the form "start with …", "end with …" or
"mention that …": the application handles those itself and the model never sees
them.

## Volume and variety

30 rows for the first pass: roughly half with `instruction: null`, the rest
spread across the steers above. Vary the underlying message — late delivery,
missed delivery, damaged parcel, wrong address, cancellation, collection
request, delay notice. No two rows may share the same first four words.

## Check before you finish

Every row valid JSON on one line; every number and `dl-####` from `msg` present
in `target`; no added digits; no greeting; no sign-off; `target` is 0.6–1.4× the
length of `msg`.
