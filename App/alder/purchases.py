"""Review competing purchases and link evidence without generating a second posting."""
import unicodedata
from .core import choice, field, number, require, digest
from . import unfinished


def reference_key(value):
    canonical = unicodedata.normalize("NFKC", value).strip().casefold()
    return "".join(ch for ch in canonical if ch.isalnum()) or canonical


def candidates(c, kind, supplier, reference):
    other = "Expense" if kind == "Bill" else "Bill"
    key = reference_key(reference)
    found = []
    for doc in c.events(kind) + c.events(other):
        if doc["data"]["contact"] != supplier or reference_key(doc["ref"]) != key:
            continue
        exact = doc["ref"].casefold() == reference.casefold()
        found.append((doc["kind"] == kind and exact, exact, doc))
    return sorted(found, key=lambda x: (not x[0], not x[1], -x[2]["id"]))


def review(c, p):
    from .trade import open_item
    c.write()
    kind = choice(p.get("kind"), ("Bill", "Expense"))
    supplier = c.get(p.get("contact"), "Supplier")["id"]
    hits = candidates(c, kind, supplier, field(p, "ref", 45))
    rows = []
    for blocked, exact, doc in hits:
        data = doc["data"]
        remaining = 0
        if doc["kind"] == "Bill":
            remaining, _ = open_item(doc, c.events(parent=doc["id"]))
        rows.append(dict(id=doc["id"], ref=doc["ref"], kind=doc["kind"], day=doc["day"],
                         journal=doc["journal"], supplier=data["name"], memo=data["memo"],
                         amount=data["gross"], currency=data["currency"], due=remaining,
                         blocked=blocked, exact=exact))
    return {"matches": rows}


def decide(c, p, kind, supplier, reference):
    hits = candidates(c, kind, supplier, reference)
    if not hits:
        require(not p.get("distinctFrom"), "The supplier or reference changed. Review the purchase again.", 409)
        return None
    blocked, exact, first = hits[0]
    require(not blocked, f"{kind} {reference} already exists for this supplier. Open document #{first['id']} in Purchases.", 409)
    ids = [e["id"] for _, _, e in hits]
    require(p.get("distinct") == "yes" and str(p.get("distinctFrom")) == str(ids[0])
            and str(p.get("reviewedPurchases", ids[0])) == ",".join(map(str, ids)),
            f"This supplier already has {first['kind']} {first['ref']}. Attach a receipt to the existing document or confirm a distinct purchase.", 409)
    return dict(source=ids[0], reviewed=ids, reason=field(p, "distinctReason", 210))


def link_receipt(c, p, blob):
    """All changes, including finishing the caller's draft, share one transaction."""
    doc = c.get(p.get("id"), "Bill", "Expense")
    require(p.get("confirmed") == "yes", "Confirm that the receipt belongs to the selected purchase.")
    if p.get("workId"):
        draft = next((x for x in unfinished.visible(c) if x["workId"] == p["workId"]), None)
        require(draft and draft["kind"] in ("Bill", "Expense")
                and str(draft["fields"].get("contact")) == str(doc["data"]["contact"])
                and reference_key(draft["fields"].get("ref", "")) == reference_key(doc["ref"]),
                "This draft no longer matches the supplier and reference. Reopen it in Purchases.", 409)
        unfinished.finish(c, p, draft["kind"])
    checksum = digest(blob)
    require(not any(e["journal"] == doc["journal"] and e["data"]["sha256"] == checksum
                    for e in c.events("File")),
            "This receipt is already attached. Open the purchase to see it. Any saved draft remains available.", 409)
    return doc

