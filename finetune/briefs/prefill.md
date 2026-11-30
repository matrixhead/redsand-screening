# BRIEF — synthetic training data for the SwiftRoute intake assistant

You are writing **training data** for a small local language model that helps a
logistics dispatch office turn short notes into structured records. The model is
not the product: a human always reviews. Realism and label correctness matter
more than volume or cleverness.

Read this whole file before writing. Write only the file you are told to write.

## The label space

A note is one of two **kinds**. Inside a kind there are **records** — exactly one
per note. Every row carries the kind, the record, and that record's fields.

| flow | kind | record | fields |
|---|---|---|---|
| F1 | `field_update` | `delivery_completed` | `delivery_id`, `left_with` |
| F2 | `field_update` | `unsuccessful_delivery` | `delivery_id`, `reason` |
| F3 | `field_update` | `delivery_delayed` | `minutes_late`, `reason` |
| F4 | `field_update` | `query` | `query` |
| F5 | `customer_ticket` | `delivery_delayed` | `delivery_id` |
| F6 | `customer_ticket` | `cancellation_request` | `delivery_id` |

What each means, in the office's own words:

- **F1** — the driver says a drop went through ("delivered, left with the
  neighbour"). `left_with` is who took it, in the note's own words.
- **F2** — the driver says a drop could not be made ("no answer, carded").
  `reason` is the cause only, in the note's words.
- **F3** — the *driver* says a stop or run is running late. `minutes_late` is a
  whole number of minutes, and **only when the note states it**. `reason` is why.
- **F4** — the *driver* asks a question and needs an answer. `query` is the
  question copied **word for word**.
- **F5** — the *customer* says a delivery is late, missing or never arrived.
- **F6** — the *customer* says they no longer want the delivery.

The F3/F5 split is voice, not meaning: a driver reporting lateness is F3, a
customer complaining about lateness is F5.

## Output format

One JSON object per line (JSONL), nothing else in the file — no markdown, no
blank lines, no comments:

```json
{"note": "dl-2210 no answer, carded, retry tomorrow", "kind": "field_update", "record": "unsuccessful_delivery", "fields": {"delivery_id": "dl-2210", "reason": "no answer, carded"}, "family": "terse-driver", "hard": false}
```

- `note` — what a person would actually type. String.
- `kind`, `record` — from the table above. Both `null` only for a NEG row.
- `fields` — exactly the keys of that record, and **only those**. Omit a key
  when the note does not state it. Never write `null` inside `fields`.
- `family` — one of: `terse-driver`, `customer-polite`, `customer-terse`,
  `spelled-out`, `typos`, `bracketed-id`. Pick what fits.
- `hard` — `true` for a near-miss row (a note that looks like one flow but is
  really another), `false` otherwise.

## Non-negotiable rules

1. **Every field value must be visible in the note.** If the note says "late"
   with no number, `minutes_late` is omitted — never guessed. If the note has no
   delivery number, `delivery_id` is omitted.
2. **`query` is copied verbatim** from the note, same words, same order, no
   punctuation added.
3. **The note never names the answer.** No "delayed", "failed", "query",
   "customer_ticket", "left_with" in the note unless a real person would say it
   ("cancel" is fine — it is what the customer says).
4. **Delivery ids are always `dl-` plus exactly four digits**, e.g. `dl-1070`,
   lowercase in the note unless the family is `typos`/`bracketed-id`.
5. **People and places**: British spelling, Leeds/UK context, driver names from
   this list — Sam, Amir, Kasia, Tom, Priya, Dan, Mo, Becky. No company names.
6. **Voice**: drivers are telegraphic and lowercase, no full stops, often no
   subject ("no answer at dl-2231"). Customers write short polite sentences,
   sometimes with "hi" and a name.
7. **No two rows may open with the same four words.** Vary the phrasing; do not
   produce a table of near-identical lines.
8. Notes are **6–16 words**. No emoji, no postcodes, no full addresses.

## Hard negatives

About a third of your rows should be `hard: true`. A hard negative **looks
like** your assigned flow but belongs to a different one. Label it with its
*true* flow. Examples of the confusion each flow must expose:

- F1 vs F2: "delivered" but actually "no answer"; "left with" but actually the
  customer complains it never arrived.
- F3 vs F5: driver-late vs customer-late; "late" with a number vs "still not
  here" with none.
- F4 vs F2: "do I card it?" (question) vs "carded it" (done).
- F6 vs F3/F5: "move it to Friday" (late) vs "cancel it" (F6).

## NEG rows

For the NEG assignment only: notes that must produce **nothing**. These have
`"kind": null, "record": null, "fields": {}`. They are:
irrelevant office chatter ("milk run out, who's ordering"), notes with no
dispatch content, and notes that are too ambiguous to classify. They must still
sound like something a person might type into the box.

## Quality bar

Before you finish, re-read your own file and check: every row is valid JSON on
one line; every `fields` key belongs to that record; no `minutes_late` without a
number in the note; no verbatim repeats. Delete or rewrite anything that fails.
