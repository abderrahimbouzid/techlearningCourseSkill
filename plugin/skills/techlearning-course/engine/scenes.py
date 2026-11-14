"""Scene constructors for narrated video lessons. `say` is the narration (and the caption)."""


def T(h, sub, say):
    """Title scene."""
    return {"t": "title", "h": h, "sub": sub, "say": say}


def B(h, items, say):
    """Bullet list (3-4 short items)."""
    return {"t": "bullets", "h": h, "items": items, "say": say}


def F(h, nodes, say):
    """Flow: [[title, detail], ...] joined by arrows (3-5 nodes)."""
    return {"t": "flow", "h": h, "nodes": nodes, "say": say}


def C(h, items, say):
    """Cards: [[title, detail], ...] (3-4 cards)."""
    return {"t": "cards", "h": h, "items": items, "say": say}


def K(h, code, say):
    """Code block (always left-to-right)."""
    return {"t": "code", "h": h, "code": code, "say": say}


def G(h, big, sub, say):
    """One big statement or number."""
    return {"t": "big", "h": h, "big": big, "sub": sub, "say": say}
