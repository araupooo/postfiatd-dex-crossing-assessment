# Postfiatd DEX crossing and pathfinding assessment

Pinned postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
[source]/[modelled] labels.

## Inventory [source]

| Element | Evidence |
|---|---|
| Quality from rate out/in | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/libxrpl/protocol/Quality.cpp#L35-L38 |
| Bad expiration (0) rejected | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L88-L92 |
| Expired offer check at creation/crossing | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L195 |
| Pathfinder best paths bounded by maxPaths | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/paths/Pathfinder.h#L69-L79 |

## Harness [modelled]

Best-quality-first crossing, partial fill, expired skipped,
worse-than-limit not crossed, shrunk-manifest abort,
manifest-tamper abort with full digests.

## Findings

1. **MEDIUM** [modelled] Quality ordering is deterministic but
   public book enables front-running/sandwich around large takers.
2. **LOW** [source] Pathfinding bounded by maxPaths; illiquid
   pairs may miss routes beyond the bound (Pathfinder.h#L69-L79).
3. **LOW** [source] Expiration must be nonzero and is checked;
   stale offers still occupy book until touched
   (CreateOffer.cpp#L88-L92, #L195).

Remediation: limit orders with quality caps, monitor book depth,
expire/cancel stale offers.

Claim index: inventory→permalinks, cases→evidence/harness.log,
digests→evidence/SHA256SUMS verified in CI before regeneration.
