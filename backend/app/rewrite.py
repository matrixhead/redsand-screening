"""Rewrite assistant: say the same thing in professional English.

One call to the same local llama.cpp server the prefill assistant uses, and
nothing else: the reply lands in the textarea for the operator to read, edit,
and save. A failure returns None and the wording stays exactly as typed.

Facts are not the model's to change. It keeps every number, name, time and
delivery reference as written and adds nothing -- no new promise, no new
apology -- because the message goes to a customer under the office's name.
"""

import re

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from pydantic import SecretStr

from .demo import chat_kwargs
from .prefill import MODEL, URL

TIMEOUT = 10  # seconds; a rewrite is one short call, not a conversation
MAX_TOKENS = 220

SYSTEM = (
    "Rewrite a message to a customer in clear, professional English.\n"
    "Change only the wording. Every number, name, time, date and delivery "
    "number in the message must appear in the rewrite.\n"
    "Keep the whole message: do not shorten it, summarise it, or leave "
    "anything out.\n"
    "Add no facts, promises or apologies that are not already there.\n"
    "Write the message body only, as a text message. Do not write an email: "
    "no subject line, no greeting, no sign-off, no signature.\n"
    "Reply with the rewritten message only.\n\n"
    "Example\n"
    "Message: sorry the dl-4412 delivery missed you today we will try again "
    "tomorrow between 9 and 12\n"
    "Rewrite: We are sorry the dl-4412 delivery missed you today. We will try "
    "again tomorrow between 9 and 12."
)

# Warmth is the one instruction the long prompt handles badly: the model
# invents a greeting and a conversation. A short, narrow prompt keeps it safe.
FRIENDLY = (
    "Rewrite this customer message in professional English with a friendly, "
    "helpful tone. You may add one short sentence of sympathy. Keep all "
    "numbers, names and times. Reply with the whole message only."
)

_START = re.compile(
    r"^(?:please\s+)?(?:start|begin|open)(?:\s+the\s+message)?\s+with"
    r"\s*[:\-]?\s*(.+)$",
    re.IGNORECASE,
)
_END = re.compile(
    r"^(?:please\s+)?(?:end|finish|close)(?:\s+the\s+message)?\s+with"
    r"\s*[:\-]?\s*(.+)$",
    re.IGNORECASE,
)
_MENTION = re.compile(
    r"^(?:please\s+)?(?:mention|add|include)\s+that\s+(.+)$", re.IGNORECASE
)
_FRIENDLY = re.compile(
    r"friendl|warm|polite|kind|nicer|softer|sympath|empath", re.IGNORECASE
)
_LESS = re.compile(
    r"\b(?:less|no|not|stop|don't|dont|without)\b", re.IGNORECASE
)


def rewrite(msg: str, instruction: str | None = None) -> str | None:
    """A professional rewrite of `msg`, or None when the model cannot answer.

    `instruction` is the operator's own steer -- shorter, warmer, plainer.
    Most instructions become the one instruction in the system prompt, with
    the message alone as the input: a model this small follows that far better
    than the same instruction appended to a long list of rules.

    A few instructions are too literal to leave to the model. "Start with",
    "end with" and "mention that" are applied to a plain rewrite here, so the
    requested words arrive exactly and the message itself never changes to
    satisfy them. Warmth gets its own short prompt: asked for directly, this
    model invents a greeting and a conversation that never happened.
    """
    text = " ".join(msg.split())
    if not text:
        return None

    steer = " ".join((instruction or "").split())[:300]
    start = _START.match(steer)
    end = _END.match(steer)
    mention = _MENTION.match(steer)

    plain = [
        SystemMessage(SYSTEM),
        HumanMessage(f"Rewrite this message:\n\n{text}"),
    ]
    messages = plain
    if steer and not (start or end or mention):
        if _FRIENDLY.search(steer) and not _LESS.search(steer):
            messages = [SystemMessage(FRIENDLY), HumanMessage(text)]
        else:
            system = (
                "Rewrite this customer message in professional English. "
                f"{steer}. Keep all numbers, names and times. "
                "Reply with the whole message only."
            )
            messages = [SystemMessage(system), HumanMessage(text)]

    chat = ChatOpenAI(
        base_url=f"{URL}/v1",
        api_key=SecretStr("local"),
        model=MODEL,
        temperature=0,
        max_completion_tokens=MAX_TOKENS,
        timeout=TIMEOUT,
        max_retries=0,
        **chat_kwargs(),
    )
    try:
        reply = chat.invoke(messages)
    except Exception:
        return None

    content = reply.content
    if not isinstance(content, str):
        return None
    body = _plain(content)
    if not body:
        return None

    if start:
        body = _prefixed(_clause(start.group(1)), body)
    if end:
        body = _suffixed(body, _clause(end.group(1)))
    if mention:
        body = _suffixed(body, _clause(mention.group(1)))
    return body


def _plain(reply: str) -> str | None:
    """The message alone, without the wrapper a small model likes to add.

    Even told not to, a model this small falls back to email shape: a subject
    line, "Dear customer", a sign-off. Those are not the operator's words, so
    they are removed rather than shown in the textarea.
    """
    text = reply.strip()
    text = re.sub(r"(?m)^\s*-{3,}\s*$", "", text)
    text = _LABEL.sub("", text)
    before = text
    text = _WRAPPER.sub("", text)
    if text != before:
        # Commentary, then the message in quotes; keep only the message.
        quoted = re.match(r"^[\"“'](.+?)[\"”']", text, flags=re.S)
        if quoted:
            text = quoted.group(1)
    text = re.sub(r"^(?:\s*-{3,}\s*)+", "", text)
    if re.match(r"^(?:\*\*|__)?subject\b", text, flags=re.I):
        greeting = re.search(r"\b(?:dear|hi|hello)\b", text, flags=re.I)
        if greeting:
            text = text[greeting.start() :]
        else:
            text = re.sub(
                r"^(?:\*\*|__)?subject(?:\*\*|__)?\s*:\s*", "", text, flags=re.I
            )
    text = re.sub(
        r"^(?:\*\*|__)?dear\b[^,:.!?\n]*[,:]?[ \t]*\n*\s*", "", text, flags=re.I
    )
    text = re.sub(
        r"\n+(?:best|kind|warm)\s+regards\b[\s\S]*$", "", text, flags=re.I
    )
    text = re.sub(r"\n+sincerely\b[\s\S]*$", "", text, flags=re.I)
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'`":
        text = text[1:-1].strip()
    text = text.replace("**", "")
    text = " ".join(text.split())
    return text or None


def _clause(raw: str) -> str:
    """The operator's words, ready to sit at an edge of the message."""
    text = " ".join(raw.split()).strip(" \"'`“”")
    if not text:
        return ""
    text = text[0].upper() + text[1:]
    return text if text[-1] in ".!?" else f"{text}."


def _prefixed(clause: str, body: str) -> str:
    if not clause:
        return body
    stem = clause.rstrip(".!?").lower()
    if body.lower().startswith(stem):
        return body
    return f"{clause} {body}"


def _suffixed(body: str, clause: str) -> str:
    if not clause:
        return body
    stem = clause.rstrip(".!?").lower()
    if body.lower().rstrip(".!?").endswith(stem):
        return body
    return f"{body} {clause}"


# "Sure! Here's a more friendly version of your message: "...""
# Commentary wrapped around the message itself, rather than the message.
_WRAPPER = re.compile(
    r"^(?:\*\*|__)?\s*(?:(?:sure|okay|ok)[!,.]?\s*)?"
    r"(?:here(?:'s| is)\s+)?(?:a\s+)?(?:more\s+)?"
    r"(?:(?:friendly|formal|professional|polite|warm|concise|shorter)\s+)?"
    r"(?:rewritten|revised|updated|rewrite|version|message|text)"
    r"(?:\s+(?:version|message|rewrite|text))?"
    r"(?:\s+of\s+(?:your|the)\s+message)?"
    r"(?:\s+with\s+[^:]+)?"
    r"\s*(?:\*\*|__)?\s*:\s*(?:\*\*|__)?\s*",
    re.IGNORECASE,
)


# "Rewritten: ...", "Here is the rewritten message: ...", "**Rewrite:** ..."
# A label is the model talking about the message instead of writing it.
_LABEL = re.compile(
    r"^(?:\*\*|__)?\s*(?:(?:sure|okay|ok)[,!.]?\s+)?"
    r"(?:here(?:'s| is)\s+(?:a\s+|the\s+)?)?"
    r"(?:professional\s+)?(?:rewritten|rewrite|revised|updated|message|"
    r"translation|translated)"
    r"(?:\s+(?:en|in)\s+\w+)?"
    r"(?:\s+(?:message|text|version))?\s*(?:\*\*|__)?\s*:\s*(?:\*\*|__)?\s*",
    re.IGNORECASE,
)
