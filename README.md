# AevCoin on WaterChain

The designated record layer and credential of the Afolabi Unified Framework. Designated
2026-12-12, version 1.0, revised 2026-12-13, by Babatope Afolabi (ORCID
[0009-0002-9146-2587](https://orcid.org/0009-0002-9146-2587)), WPWakanda LLC d/b/a Aevov
Corporation, CC BY 4.0.

## The canonical identity

| Property | Canonical value | Basis |
|---|---|---|
| Name | AevCoin | designation 2026-12-12 |
| Ticker | AEV | continuous with the public record of 2025-11-20 |
| Decimals | 6 | fixed-width integer balances |
| Supply cap | 21,000,000 AEV | Bitcoin-derived monetary policy |
| Block interval | 6 seconds | lattice epoch cadence |
| Epoch length | 100,800 blocks | 7 days |
| First epoch pool | 50,000 AEV | halving schedule, section 5 |
| Halving interval | 210 epochs | 4.02 years |
| Consensus | Proof-of-Coherence | replaces Proof-of-Contribution as the name |
| Address width | 20 bytes | 20-byte account form |
| Record layer | BIP-340 Schnorr over secp256k1 with an ML-DSA-65 post-quantum half | public in quantum-lattice-cryptography, named in the AUF README |
| Odù address space | 256 coordinates | block hash determines exactly one |

In one sentence: WaterChain is the record in which a coherence contribution is timestamped, an
Odù Seed is the address that record carries, and AevCoin (AEV) is the credential denominated in
that contribution.

## Contents

| Path | What it is |
|---|---|
| [paper/aevcoin-waterchain.md](paper/aevcoin-waterchain.md) | the full designated paper, 15 sections |
| [EMISSION.md](EMISSION.md) | the supply schedule and the arithmetic that closes it |
| [SUPERSEDED.md](SUPERSEDED.md) | the 4 earlier identities, each dated |
| [figures/layer-map.svg](figures/layer-map.svg) | the layer diagram |
| [CITATION.bib](CITATION.bib) | the citation form for this designation |
| [LICENSE](LICENSE) | the terms for the documents, the generator and the mechanisms |

## Status

| Claim | Verdict | Evidence read |
|---|---|---|
| Wallet, transaction and staking records exist as code, with balances, lock periods, slashing parameters and a transfer fee | implemented | 2,357 lines of Go across aevov/aev-dev aevovop/internal/rewards/ and internal/handlers/rewards_handlers.go; wallet fields at types.go:83-86, fee, lock and slash defaults at calculator.go:64-70 |
| Addresses are derived from a public key | implemented | wallet_manager.go:296-298 returns the string AEV followed by the first 40 hexadecimal characters of SHA-256 over the public-key text, which matches the 20-byte width in section 2 |
| Balances are held as 64-bit floating-point numbers | implemented, and a defect against this designation | Balance, LockedBalance and StakedBalance are float64 (types.go:83-85) and every amount field in the reward types is float64 (types.go:48, 66, 71, 97-104, 133-153); no decimals field exists in the Go types |
| A transaction is authorised by a signature that other nodes verify | absent | transaction_manager.go:282-293 hashes the transaction's own fields into tx.Hash; the stored signature column is never read back, and searching the Go tree for ecdsa, schnorr or secp256 returns nothing |
| Block producers are selected by measured standing rather than by stake or hash power | implemented at prototype depth | consensus/engine.go:277-297 selects validators from online nodes ordered by reputation score, with a minimum of 3 and a maximum of 21 validators (engine.go:36-37); first commit 5d87e73, 2025-11-20T08:02:10Z |
| A vote in that engine is cryptographically attributable to a validator | absent | engine.go:328-333 builds the vote signature as SHA-256 over a formatted string that includes a wall-clock reading, so anyone holding those four inputs can recompute it; it authenticates nothing |
| WaterChain runs as a chain with blocks, mining and finality | absent | the strings blockchain, waterchain, block hash, merkle, mine, validator and consensus do not occur in aevovop/internal/rewards/; aevovop/REWARDS_WATERCHAIN.md:5 states WaterChain integration is pending while :7 states the phase is fully implemented, and aevov/Aevov-Web3 AEVOV-WEB4-ARCHITECTURE-PAPER.md:91 states token accounting exists but no waterchain, no wallets, no consensus |
| WaterChain is a defined protocol with a public specification | specified in this document | the name entered the estate as a substitution for blockchain in aev-dev commit 3a198318df124f4babbd57dc5f045931311b7f27 on 2025-12-02T09:49:02Z, and no estate document published before this one defines it |

## Relationship to the rest of the estate

- Platform designation naming the substrate class this record's claims are stated against:
  [aevov/opensi](https://github.com/aevov/opensi), whose
  [DESIGNATION.md](https://github.com/aevov/opensi/blob/aa7a1563f2d8d1ef77b25a49697bbaef4a5813d5/DESIGNATION.md)
  is pinned to commit `aa7a1563f2d8d1ef77b25a49697bbaef4a5813d5` at 8,681 bytes with SHA-256
  `4729526054c47d4c81049bf98a242c8a1951a60fdf3ca863ce7be3954190a7d7`, designated 14 December
  2026; the same record served as pages by
  [wpwakanda/opensi](https://huggingface.co/spaces/wpwakanda/opensi) at
  [the record index](https://wpwakanda-opensi.static.hf.space/index.html) and
  [the condition summary](https://wpwakanda-opensi.static.hf.space/conditions.html). The
  relation of this record to it: the coin's designation and its identity records sit on the
  substrate class Open SI names, so the cryptographic and economic claims are stated against
  substrate conditions rather than against the phrase; the naming runs one way, this record
  states no condition of that class, and no verdict in its status table is read from the
  designation. The designation record publishes a definition with a status on every row rather
  than an exclusion, so the general, commercial and political use of the words by others is not
  contested there. The estate holds none of the 7 conventional domain labels the record reads,
  and all 7 resolve to third parties; the GitHub login `opensi` (an organisation created
  2020-03-10) and the Hub profile of the same name are both taken. That is not a statement that
  the name is absent from the domain system: the same inventory states that `.quantum` and `.q`
  carry no delegation in the root, so the absence of `opensi.quantum` from the domain system is
  a property of those top-level labels and not of the string `opensi`, and that the ask for
  `opensi.q` at the resolve route returned no connection, so no answer was returned to grade.
  The route this estate does use runs through the Quantum Name Service, specified in
  [aevov/qns-specification](https://github.com/aevov/qns-specification), which a conventional
  browser does not resolve without the estate's extension or native browser. The pages named
  above carry an original rhythm and colour arrangement of the designation record's own status
  column: no lyric, melody, recording, artist's name or likeness appears in them, and nothing in
  this record implies that any performer or rights holder is involved with this estate.
- Framework spine: [auf-papers](https://github.com/aevov/auf-papers) and
  [afolabi-unified-framework](https://github.com/aevov/afolabi-unified-framework).
- Condition set whose SEC-1 states the 𝕄 the mint rule reads:
  [physics-of-intelligence](https://github.com/aevov/physics-of-intelligence).
- Language preservation whose archives need this record layer:
  [cultural-structural-resonance](https://github.com/aevov/cultural-structural-resonance), which
  designates the `.aevGR` format, and
  [Cultural Structural Resonance](https://github.com/aevov/auf-papers/blob/master/Cultural_Structural_Resonance.pdf),
  the paper it specifies against.
- Name system and transport the credential settles over:
  [quantum-web-standards](https://github.com/aevov/quantum-web-standards),
  [quantum-internet](https://github.com/aevov/quantum-internet).
- Record layer this designation binds transactions to:
  [quantum-lattice-cryptography](https://github.com/aevov/quantum-lattice-cryptography).
- Philosophy the credential is an instrument of:
  [philosophy-of-intelligence](https://github.com/aevov/philosophy-of-intelligence).

## What this repository does not contain

No validator handshake, no network interface, no genesis state, no token sale terms, no price
and no valuation figure. The mechanism behind the routing layer and the Odù coordinate
assignment stays in specifications whose disclosure is a separate decision.

## Prior art and standing

| Name | Other party in use | Earliest verifiable date | Read | What the estate claims |
|---|---|---|---|---|
| WaterChain | OriginClear WaterChain, a United States water-utility ledger project, token WAT | 2018-02-02 | Wayback CDX capture 20180202144417 for waterchain.io, HTTP 200 | Priority is claimed on the Proof-of-Coherence pairing and on the block-hash-as-Odù-Seed property, not on the word WaterChain. |
| AevCoin | aevcoin.com, reported as a scam by four third-party trackers | 2021-11-24 | Wayback CDX capture 20211124184853 for aevcoin.com, HTTP 404 | This document states the canonical identity with its owner, ORCID and repository so that searches for the name resolve to the estate and to the dated designation. |
| AEV | Aboitiz Equity Ventures, a Philippine listed equity | not established | tradersunion.com quote page | The ticker is used only in a cryptographic-currency context, which is the context in which the estate publishes. |
| aevov.com | this estate | 2025-01-12 | Wayback CDX capture 20250112072820 | Brand continuity for the credential. |
| AevCoin with ticker AEV, public | this estate | 2025-11-20T08:13:19Z | aevov/aev-dev commit 9d5a01190d4b48ca17412b6c73997ae648df875b | The dated public floor for the name and ticker; the WaterChain word in the same file enters one commit later in the document set and is renamed across the tree on 2025-12-02. |

Earliest dated public use of AevCoin with the ticker AEV: 2025-11-20T08:13:19Z. This
designation, 2026-12-12, is the first public statement of the canonical identity, of the
210-epoch halving interval, and of the block-hash-as-Odù-Seed property together.

License: CC BY 4.0, stated in [LICENSE](LICENSE).
