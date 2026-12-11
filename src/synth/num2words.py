"""Minimal Czech cardinal numbers (nominative) for stray digits in LLM output."""

from __future__ import annotations

import re

ONES = ["nula", "jedna", "dva", "tři", "čtyři", "pět", "šest", "sedm", "osm", "devět", "deset", "jedenáct",
        "dvanáct", "třináct", "čtrnáct", "patnáct", "šestnáct", "sedmnáct", "osmnáct", "devatenáct"]
TENS = ["", "", "dvacet", "třicet", "čtyřicet", "padesát", "šedesát", "sedmdesát", "osmdesát", "devadesát"]
HUNDREDS = ["", "sto", "dvě stě", "tři sta", "čtyři sta", "pět set", "šest set", "sedm set", "osm set", "devět set"]


def _below_1000(n: int) -> str:
    parts = []
    h, r = divmod(n, 100)
    if h:
        parts.append(HUNDREDS[h])
    if r >= 20:
        t, o = divmod(r, 10)
        parts.append(TENS[t] + (f" {ONES[o]}" if o else ""))
    elif r or not parts:
        parts.append(ONES[r])
    return " ".join(parts)


def cardinal(n: int) -> str:
    if n < 0:
        return "mínus " + cardinal(-n)
    if n < 1000:
        return _below_1000(n)
    if n < 1_000_000:
        th, r = divmod(n, 1000)
        if th == 1:
            head = "tisíc"
        elif th in (2, 3, 4):
            head = {2: "dva", 3: "tři", 4: "čtyři"}[th] + " tisíce"
        else:
            head = _below_1000(th) + " tisíc"
        return head + (f" {_below_1000(r)}" if r else "")
    # Long numbers (ids, phone numbers): digit by digit.
    return " ".join(ONES[int(d)] for d in str(n))


def spell_digits(text: str, keep: re.Pattern | None = None) -> str:
    """Replace digit groups with words, leaving `keep` matches intact."""
    protected: list[str] = []

    def protect(m: re.Match) -> str:
        protected.append(m.group(0))
        return chr(0xE000 + len(protected) - 1)  # private-use char, no digits

    if keep is not None:
        text = keep.sub(protect, text)

    def repl(m: re.Match) -> str:
        s = m.group(0).replace(" ", "")
        if len(s) > 6:
            return " ".join(ONES[int(d)] for d in s)
        return cardinal(int(s))

    text = re.sub(r"\d+(?: \d{3})*", repl, text)
    return re.sub("[\ue000-\uefff]", lambda m: protected[ord(m.group(0)) - 0xE000], text)
