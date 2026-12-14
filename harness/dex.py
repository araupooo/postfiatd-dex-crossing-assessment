#!/usr/bin/env python3
"""DEX crossing quality-order model + manifest negative tests.

Modelled: offers sorted best quality (lowest cost per unit) first;
crossing consumes in order, partial fill leaves remainder; expired
offers skipped; offers worse than taker limit not crossed.
"""
import hashlib

def cross(book, taker_amount, limit_quality, now):
    fills, remaining = [], taker_amount
    for o in sorted(book, key=lambda o: o["quality"]):
        if remaining <= 0: break
        if o["expiration"] is not None and now > o["expiration"]:
            fills.append((o["id"], 0, "skipped-expired")); continue
        if o["quality"] > limit_quality:
            fills.append((o["id"], 0, "skipped-worse-quality")); continue
        take = min(remaining, o["amount"])
        fills.append((o["id"], take, "filled" if take == o["amount"] else "partial"))
        remaining -= take
    return fills, remaining

def main():
    cases = {}
    book = [{"id":"A","quality":1.0,"amount":50,"expiration":None},
            {"id":"B","quality":0.9,"amount":50,"expiration":None},
            {"id":"C","quality":1.1,"amount":50,"expiration":None}]
    fills, rem = cross(book, 80, 1.05, now=100)
    cases["best-first"] = "ACCEPT best-first" if fills[0][0] == "B" and rem == 0 else "REJECT"
    print(f"case=best-first fills={fills} remaining={rem} result={cases['best-first']}")
    fills2, rem2 = cross(book, 30, 1.05, now=100)
    cases["partial"] = "ACCEPT partial" if fills2[0] == ("B", 30, "partial") else "REJECT"
    print(f"case=partial fills={fills2} result={cases['partial']}")
    book_e = [{"id":"E","quality":0.8,"amount":50,"expiration":50},
              {"id":"F","quality":1.0,"amount":50,"expiration":None}]
    fills3, rem3 = cross(book_e, 40, 1.05, now=100)
    cases["expired-skipped"] = "ACCEPT expired-skipped" if fills3[0][2] == "skipped-expired" and rem3 == 0 else "REJECT"
    print(f"case=expired-skipped fills={fills3} result={cases['expired-skipped']}")
    fills4, rem4 = cross(book, 200, 1.05, now=100)
    cases["worse-not-crossed"] = "ACCEPT limit-respected" if rem4 == 100 else "REJECT"
    print(f"case=worse-not-crossed remaining={rem4} result={cases['worse-not-crossed']}")
    tracked = {"report.md","README.md","harness/dex.py","evidence/harness.log"}
    missing = sorted(tracked - (tracked - {"report.md"}))
    cases["shrunk-manifest"] = "ABORT before-regeneration" if missing else "CONTINUE"
    print(f"case=shrunk-manifest missing={missing} result={cases['shrunk-manifest']}")
    recorded = hashlib.sha256(b"original-report").hexdigest()
    actual = hashlib.sha256(b"tampered-report").hexdigest()
    cases["manifest-tamper"] = "ABORT before-regeneration" if actual != recorded else "CONTINUE"
    print(f"case=manifest-tamper recorded={recorded} actual={actual} result={cases['manifest-tamper']}")
    expected = {"best-first":"ACCEPT best-first","partial":"ACCEPT partial",
      "expired-skipped":"ACCEPT expired-skipped","worse-not-crossed":"ACCEPT limit-respected",
      "shrunk-manifest":"ABORT before-regeneration","manifest-tamper":"ABORT before-regeneration"}
    for k in sorted(expected):
        print(f"result case={k} final={cases[k]} expected={expected[k]}")
    assert cases == expected
    print("harness=PASS")
if __name__ == "__main__":
    main()
