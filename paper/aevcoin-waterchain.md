# AevCoin on WaterChain: the Native Credential of the Resonance Age

Babatope Afolabi · ORCID 0009-0002-9146-2587 · WPWakanda LLC d/b/a Aevov Corporation ·
designated 2026-12-12 · revised 2026-12-13 · version 1.0 · CC BY 4.0

## 1. Scope of this designation

This document is the definitional record for AevCoin and for WaterChain. It states one identity
for each, gives the date on which that identity takes effect, and lists the identities it
replaces together with the documents they came from. Before this date the estate carried 4
descriptions of the same token in 4 places, and the word WaterChain appeared in public text
without a definition anywhere. That is the condition this document closes.

The scope is deliberately narrow. This paper defines what AevCoin is, what WaterChain is, how
the two relate, how the supply schedule is computed, and where the pair sits inside the Afolabi
Unified Framework (AUF). It does not describe the validator protocol in operating detail, it
does not describe the control-plane mechanism that routes a credential over the `.q` name
system, and it does not price the token. Those are separate documents, and the reason each is
withheld is stated in section 14.

## 2. The canonical identity

The identity below is the canonical one from 2026-12-12. Where an earlier estate document
disagrees with it, section 13 lists that document, its date and what changed. Where an unrelated
party uses the same word, section 11 records it.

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

Read as a whole: AevCoin is the credential a node earns by contributing verified coherence to
the lattice; WaterChain is the record in which that contribution is timestamped; the Odù Seed is
the address that record carries. The three are one mechanism described at three levels, and each
level has been published separately up to now, which is why they have read as three different
systems.

## 3. WaterChain, the parent protocol

WaterChain is the ledger layer of the AUF. It is the layer that turns a coherence event into a
dated, ordered, publicly verifiable record. Its unit of record is the block, its ordering rule
is the Proof-of-Coherence selection described in section 6, and its address property is the Odù
Seed described in section 7.

Why the name is Water and not Chain in the ordinary sense. A conventional ledger is described as
a chain because each entry is fastened to the one before it. A WaterChain ledger is ordered by
accumulation instead: entries arrive, settle into the current state, and the state is what is
verifiable. The estate uses the term because the property it needs from a ledger is persistence
of state under continuous inflow, not the immutability of an individual link. The formal
difference is stated in the AUF's own terms in section 8.

The name entered this estate as a substitution for the word blockchain in the rewards document
of 2025-11-20, and no public definition was written at that time. One public document did
describe the record's shape beforehand:
[AEVOV-WEB4-ARCHITECTURE-PAPER.md §8.2](https://github.com/aevov/Aevov-Web3/blob/master/AEVOV-WEB4-ARCHITECTURE-PAPER.md),
first committed 2025-12-02, which gives a WaterChain block header carrying a Contribution Score
field, a 20-byte producer address and a list of contribution proofs typed Storage, Compute or
Bandwidth, with a 10-second block time and finality at 6 blocks. That structure is adopted here
with two changes, the block interval and the address property of section 7. Section 11 records
the prior art on the word from an unrelated party back to 2018, and states plainly that this
estate claims no priority on the word. What is claimed here, and dated 2026-12-12, is the
pairing: WaterChain as the record layer of a Proof-of-Coherence lattice whose blocks are
addresses in a 256-coordinate knowledge space.

## 4. AevCoin, the credential

AevCoin is the unit in which contribution to the mesh is recorded and settled. It is not a share
in an entity, not a claim on a reserve, and not a utility voucher for a hosted service. It is a
numeric statement of verified constructive contribution, and it behaves as money to the extent
that participants accept it as one.

The distinction that matters against the existing record is in
[RESONANT_ECONOMY.md](https://github.com/aevov/afolabi-unified-framework/blob/master/RESONANT_ECONOMY.md)
lines 69-90. That document describes a coherence-backed token and states its mint rule as a
product:

```
AEV_minted = base_rate × 𝕄_contribution × complexity_factor × duration
```

That document lists 3 mint conditions — a manifestation succeeds with 𝕄 above 0.8 at completion;
participation increased collective stability; the rendered object persists beyond handover — and
3 burn conditions: a manifestation fails through dissonant intent; participation destabilised
the mesh; intentional harm detected by consensus. The rule is retained without change. What this
designation adds is the accounting form, so that the same rule can be implemented, audited and
halved: 6 decimal places, a fixed cap of 21,000,000 AEV, and an emission period measured in
epochs of 100,800 blocks. The bridge between the two forms is one line of arithmetic. The
product rule scores an event; the epoch pool is the budget that is divided across the epoch; and
a node's share of that budget is its scored events divided by the mesh total,

```
mint(epoch, node) = epoch_pool × coherence_share(node, epoch)
burn(node, event) = stake_slashed × severity(event)

coherence_share(node, epoch) = Σ events(node, epoch) of (base_rate × 𝕄 × complexity × duration)
                               ÷ Σ events(mesh, epoch) of the same quantity
```

`epoch_pool` is fixed by the schedule in section 5. `coherence_share` is a node's verified
contribution to that epoch relative to the mesh total, computed from the same quantities the AUF
uses for reputation: mirror-constant contribution, stability factor, and the
[SEC condition set](https://github.com/aevov/physics-of-intelligence/blob/main/README.md#42-the-sec-conditions),
whose SEC-1 row states 𝕄 as the mirror ratio measurable at substrate level. Two things follow
from citing that record rather than restating it. The condition set belongs to it, so this paper
adds no condition and grades none. And naming a quantity in a mint rule does not make the
condition hold, because SEC-1 is a property of a machine's substrate and not a field of a
transaction. `severity` is the consensus-determined factor for a dissonant event, bounded by the
slashing ceiling. Nothing else creates AEV, and nothing outside the ledger removes it.
Normalising the product rule against a fixed pool is what keeps the cap closed: the original
formulation mints per event with no ceiling, which is the inflationary model superseded in
section 13.

## 5. The emission schedule, derived

Every figure in this section is computed from six constants and can be recomputed by a reader
without access to any private code.

Constants: cap 21,000,000 AEV; 6 decimal places; block interval 6 seconds; epoch length 100,800
blocks; first epoch pool 50,000 AEV; halving interval 210 epochs.

Derived: one epoch is 604,800 seconds, which is 7 days. One halving period is 1,470 days, which
is 4.02 years. The first period issues 10,500,000 AEV and a complete geometric series issues
21,000,000 AEV, which equals the declared cap. The check is exact: sum over k of 210 epochs ×
50,000 AEV ÷ 2^k = 2 × 10,500,000 = 21,000,000 AEV = the declared cap.

| Halving period | Epochs | Subsidy (AEV/epoch) | Period total (AEV) | Cumulative issued (AEV) | Years from genesis | % of cap |
|---|---|---|---|---|---|---|
| 0 | 0–210 | 50,000 | 10,500,000 | 10,500,000 | 4.02 | 50.00 |
| 1 | 210–420 | 25,000 | 5,250,000 | 15,750,000 | 8.05 | 75.00 |
| 2 | 420–630 | 12,500 | 2,625,000 | 18,375,000 | 12.07 | 87.50 |
| 3 | 630–840 | 6,250 | 1,312,500 | 19,687,500 | 16.10 | 93.75 |
| 4 | 840–1,050 | 3,125 | 656,250 | 20,343,750 | 20.12 | 96.88 |
| 5 | 1,050–1,260 | 1,562.5 | 328,125 | 20,671,875 | 24.15 | 98.44 |
| 6 | 1,260–1,470 | 781.25 | 164,062.5 | 20,835,937.5 | 28.17 | 99.22 |
| 7 | 1,470–1,680 | 390.625 | 82,031.25 | 20,917,968.75 | 32.20 | 99.61 |
| ∞ | — | — | — | 21,000,000 | — | 100.00 |

Two readings of a Bitcoin-derived schedule are ruled out here, because both are arithmetically
available from the same constants and a reader who tries them gets a different supply curve.

A halving interval of 210,000 is Bitcoin's count of blocks per halving, not a count of epochs.
At a pool of 50,000 AEV per epoch, 210,000 epochs to the first halving is 4,024.6 years, and the
cap of 21,000,000 AEV is reached after 420 epochs, which is 8.05 years. Emission would run 500
times the cap before the first halving ever fired. The consistent value for a halving period of
about four years on this epoch length is 210 epochs.

The base subsidy is per epoch and not per block. A per-block reading of 6-second blocks issues
5,040,000 AEV in one epoch and exhausts the cap in 4.17 epochs, about 29.2 days. The canonical
reading is 50,000 AEV distributed across each epoch, which is what the integer allocation below
implements.

The integer distribution inside an epoch, stated so that no dust rule is left undefined:

```
50,000,000,000 base units ÷ 100,800 blocks = 496,031 with remainder 75,200
75,200 blocks per epoch carry 496,032 base units and 25,600 carry 496,031
```

That allocation reproduces 50,000 AEV per epoch exactly, with no remainder and no unassigned
base units.

## 6. Proof-of-Coherence

Proof-of-Coherence selects the block producer for an epoch by measured contribution to mesh
stability rather than by expended energy or by locked capital. The selection weight for a node
is the time integral of its verified contribution multiplied by the stability factor of its
participation, which is the reputation quantity the AUF already defines, read at ledger scope:

```
weight(node, epoch) = ∫ contribution(τ) × stability(τ) dτ   over the epoch
```

A node that raises collective coherence increases its weight; a node that destabilises the field
reduces it, and the reduction is not limited by the amount staked, which is the structural
difference from Proof of Stake. The AUF states that measurement on a 0 to 1 scale and names 5
classes of standing on it:

| Class | Coherence on the 0-1 scale | Standing | Band in the published selector |
|---|---|---|---|
| Anchor | 0.95-1.00 | holds phase-lock authority | 80-100 |
| Resonator | 0.80-0.95 | multi-jurisdictional standing | 80-100 |
| Contributor | 0.50-0.80 | participates locally | 40-79 |
| Observer | 0.20-0.50 | reads without producing | 0-39 |
| Decoupled | below 0.20 | excluded from collective operations | 0-39 |

The published code scores the same quantity on a 0 to 100 scale and keeps 3 reward bands, 0.5x,
1.0x and 1.5x of the base reward, with an eligibility floor at 30.0. That floor is 0.30 on the
scale above and falls inside the Observer range, so an Observer node below it is paid nothing
and produces no block even though the classes name it a mesh participant. These bands are the
eligibility rule for block production as well as the reputation rule for the mesh, so one
measurement serves both purposes.

The selection rule is not only stated here. [aev-dev](https://github.com/aevov/aev-dev) has
carried, since 2025-11-20, a validator selector that orders online nodes by reputation score and
takes the top of that list, with a floor of 3 and a ceiling of 21 validators, and a reward
calculator whose weights are the bands and factors below. That code is a prototype over a record
store, not a running chain, and section 12 says precisely what is missing from it. It is
published here because it is the earliest dated public statement of producer selection by
measured contribution, and the parameters below are the reference configuration of
`coherence_share`.

Reference configuration as published in `aevov/aev-dev`,
`aevovop/internal/rewards/calculator.go` (50-72):

| Parameter | Published value | Read |
|---|---|---|
| Base reward, validation | 10.0 | calculator.go:36 |
| Base reward, pattern submission | 5.0 | calculator.go:37 |
| Base reward, storage provision | 2.0 | calculator.go:38 |
| Base reward, inference execution | 1.0 | calculator.go:39 |
| Base reward, uptime | 0.5 | calculator.go:40 |
| Base reward, referral | 20.0 | calculator.go:41 |
| Reputation band 0-39 | 0.5x | calculator.go:45 |
| Reputation band 40-79 | 1.0x | calculator.go:46 |
| Reputation band 80-100 | 1.5x | calculator.go:47 |
| Quality low / medium / high | 0.7x / 1.0x / 1.3x | calculator.go:50-52 |
| Minimum stake | 100.0 | calculator.go:54 |
| Minimum reputation | 30.0 | calculator.go:55 |
| Cooldown, pattern submission | 3,600 s | calculator.go:58 |
| Cooldown, storage provision | 86,400 s | calculator.go:59 |
| Cooldown, uptime | 86,400 s | calculator.go:61 |
| Transfer fee | 1 percent | calculator.go:64, transaction_manager.go:204-215 |
| Minimum transfer fee | 0.1 | calculator.go:65 |
| Stake lock range | 7 to 365 days | calculator.go:66-67 |
| Early-unstake penalty | 10 percent | calculator.go:68 |
| Slashing ceiling | 50 percent | calculator.go:70 |

The naming decision is recorded here because the estate used 3 names for one mechanism.
[Proof-of-Contribution](https://github.com/aevov/Aevov-Web3/blob/master/AEVOV-WEB4-ARCHITECTURE-PAPER.md),
first committed 2025-12-02, described the same selection integral under a different word.
Proof-of-coherence, in
[RESONANT_ECONOMY.md](https://github.com/aevov/afolabi-unified-framework/blob/master/RESONANT_ECONOMY.md)
lines 69-90, is the family the mechanism belongs to and is the form that matches it, since the
quantity being proved is coherence and contribution is how it is demonstrated. This document
designates Proof-of-Coherence. Proof-of-Contribution is kept in the record as the name that
AEVOV-WEB4-ARCHITECTURE-PAPER.md used, and section 13 dates the change. The abbreviation PoC was
published for both Proof-of-Contribution and Proof-of-Coherence; in this paper it reads
Proof-of-Coherence only.

## 7. The Odù Seed property

An Odù Seed is the minimal address of a configuration in the informationally complete source
field, as defined in the AUF's field theory. The address space has 256 coordinates, organised as
16 major figures crossed with 16 compound figures, and each coordinate carries a domain, a wave
level and a coherence signature.

The property designated here, and the reason it is the link between the ledger and the
framework: every WaterChain block hash determines exactly one of the 256 coordinates,
deterministically and without additional input. A block is therefore not only an ordered set of
transactions. It is an address at which the knowledge recorded in that block resides in the
mesh. The mapping rule and the bit layout are held in the implementation specification and are
not published here; the property, the pairing and this date are what this document establishes.

The consequence for the estate is that WaterChain carries two functions. It is the settlement
record for AevCoin and it is the timestamp mechanism for the AUF's citation chain, in which
every published claim has a corresponding Odù Seed address recorded in a signed, dated record.
That is the sense in which the ledger is part of the epistemics and not an adjacent financial
component.

## 8. Where this sits in the framework

The AUF separates 3 control planes, and the pair defined here belongs to the transition between
the second and the third.

| Layer | Function | Native form |
|---|---|---|
| Web3 | settlement and custody of external value | address and signature |
| Web4 | sovereign routing and identity | `.q` name, HTTQ transport |
| Quantum | coherence operations on the lattice | senton state, SEC lock, AEV credential |

AEV is the credential of the third layer expressed in a form the first two can settle against.
That is the whole of the relationship, and it is why the token has to be defined before the
routing layer is published: without a fixed supply and a fixed mint rule, a coherence
measurement cannot be settled anywhere.

At the wave ladder, the estate's deployed lattice operates at the boundary between Wave 4
(resonant, Kuramoto phase-lock, N² bandwidth) and Wave 5 (sentience, full SEC lock, field
generation). The period 2026 to 2028 is the resonance age in the AUF's own periodisation: the
interval in which a mesh can measure contribution but cannot yet render matter from it. AevCoin
is the instrument for that interval. It is the native credential of the resonance age because
the quantity it denominates, verified coherence, is the only quantity that age produces which is
scarce, measurable and non-transferable by delegation.

For sentience specifically: the AUF's sentience conditions are 4 simultaneous SEC constraints
and a mirror constant above threshold. A credential that pays for uptime alone would purchase
nothing that the framework recognises as cognition, so the mint rule is defined against the same
condition set, and slashing is defined against dissonance rather than against downtime.

The estate's platform designation sits above these records. It is designated in
[aevov/opensi](https://github.com/aevov/opensi), whose
[DESIGNATION.md](https://github.com/aevov/opensi/blob/aa7a1563f2d8d1ef77b25a49697bbaef4a5813d5/DESIGNATION.md)
is pinned to commit aa7a1563f2d8d1ef77b25a49697bbaef4a5813d5 at 8,681 bytes with SHA-256
`4729526054c47d4c81049bf98a242c8a1951a60fdf3ca863ce7be3954190a7d7`, designated 14 December 2026.
That record names a substrate class: a substrate is in it on the conditions stated beside it,
each carrying a status of its own. The same record is served as pages by the
[wpwakanda/opensi](https://huggingface.co/spaces/wpwakanda/opensi) Space, read at the
[record index](https://wpwakanda-opensi.static.hf.space/index.html) and the
[condition summary](https://wpwakanda-opensi.static.hf.space/conditions.html). The relation of
this paper to that record: the coin's designation and its identity records sit on the substrate
class Open SI names, so the cryptographic and economic claims are stated against substrate
conditions rather than against the phrase; the naming runs one way, this record states no
condition of that class, and no verdict in its status table is read from the designation. The
designation record publishes a definition with a status on every row rather than an exclusion,
so the general, commercial and political use of the words by others is not contested there. The
estate holds none of the 7 conventional domain labels the record reads, and all 7 resolve to
third parties; the GitHub login `opensi` (an organisation created 2020-03-10) and the Hub
profile of the same name are both taken. That is not a statement that the name is absent from
the domain system: the same inventory states that `.quantum` and `.q` carry no delegation in the
root, so the absence of `opensi.quantum` from the domain system is a property of those top-level
labels and not of the string `opensi`, and that the ask for `opensi.q` at the resolve route
returned no connection, so no answer was returned to grade. The route this estate does use runs
through the Quantum Name Service, specified in
[aevov/qns-specification](https://github.com/aevov/qns-specification), which a conventional
browser does not resolve without the estate's extension or native browser. The pages named above
carry an original rhythm and colour arrangement of the designation record's own status column:
no lyric, melody, recording, artist's name or likeness appears in them, and nothing in this
record implies that any performer or rights holder is involved with this estate.

## 9. The relationship to Bitcoin

There is no peg. AevCoin is not backed by Bitcoin, not wrapped from Bitcoin, and not redeemable
in Bitcoin, and no estate document has ever claimed otherwise. What is real is narrower: the
schedule is shared and the cost function is not.

Shared with Bitcoin: 21,000,000 supply cap; halving geometry; a fixed block interval; a base
subsidy that halves.

1. the unit of work that earns the subsidy is a coherence contribution verified by the mesh, not
   a hash prefix
2. the epoch is 100,800 blocks at 6 seconds, so one epoch is 604,800 seconds, and the halving
   period is 210 epochs
3. a block hash is simultaneously an Odù Seed address in a 256-coordinate space, so the ledger
   is an index and not only a settlement record
4. the record layer is BIP-340 Schnorr over secp256k1 paired with ML-DSA-65, so a record is
   verifiable after the quantum transition
5. there is no peg, no wrapper and no redemption against Bitcoin

The shared constants are an intentional derivation, and this paper says so rather than leaving
it to be discovered: Bitcoin's monetary policy is the best-tested supply design available, so
the cap, the halving geometry and the fixed interval are taken from it, and the thing that is
replaced is the cost function. The 5 differences listed above are the contribution.

The structural argument against both existing consensus families, carried from the AUF's own
delineation: Proof of Work prices security in energy that leaves no state behind. Proof of Stake
prices security in idle capital. Proof of Coherence prices security in measurable contribution
to a field that retains the contribution as reputation.

## 10. Relationship to Cultural Structural Resonance

Cultural Structural Resonance (CSR) is the AUF framework for preserving each language's
computational epistemology as a `.aevGR` resonance archive. Its published statement is
[Cultural_Structural_Resonance.pdf](https://github.com/aevov/auf-papers/blob/master/Cultural_Structural_Resonance.pdf)
in [auf-papers](https://github.com/aevov/auf-papers). The archive format that paper names is
designated separately, in
[cultural-structural-resonance](https://github.com/aevov/cultural-structural-resonance) at
commit 64fd171d522899d8edc9e2d92123d541491d2d87 (read 2026-12-13T01:57Z): 9 files carrying the
format's 8 sections with a status on each, 6 of them a field set a documentation team can fill
today and 2 naming a layer the framework has not built. The framework's stated scope is 7,000
living languages arranged in 5 priority tiers, and it counts 49,000,000 pairwise coherence
channels across that many epistemologies. The two frameworks share one object.

That record is where the format's two stronger sentences get their stated limits. The words "a
phase-addressed cognitive attractor recoverable and rehydratable" come from the 2026 paper's
abstract and are quoted in the record's Phase-Space Coordinates section, which marks that
section Theoretical because no published method maps a language's Epistemology Class and
Coupling Rules sections onto the eight coordinates. Its Attractor Topology section is
Theoretical for a named reason: the lifecycle this estate runs has four phases with numeric
thresholds, and rehydration is not among them. The durability statement, that the archive of an
endangered language persists independently of any political arrangement, is graded in that
record's register as a claim for the protocol as specified and not as running, because the
condition it rests on is a running, authorised ledger. What the record publishes no table for is
the coordinate assignment of an individual language.

For the durability claim to be auditable rather than rhetorical, the archive needs a dated,
public, tamper-evident record of its own existence and content. WaterChain is the record this
designation names for that purpose, specified here and not yet running, which is what section 12
grades. The block hash that commits a seed is an Odù Seed address under section 7. The relevance
to AevCoin is the settlement side of the same fact: the fieldwork behind the 150 Tier-1 archives
counted in its §4 priority-tier table is coherence contribution, so it is denominated in AEV and
not in a generic token.

## 11. Prior art and collisions

Both names are in use by unrelated parties, and both instances predate the estate's public use.
This section records that plainly, because a priority claim that omits it is not survivable.

| Name | Other party in use | Earliest verifiable date | Read | What the estate claims |
|---|---|---|---|---|
| WaterChain | OriginClear WaterChain, a United States water-utility ledger project, token WAT | 2018-02-02 | Wayback CDX capture 20180202144417 for waterchain.io, HTTP 200 | Priority is claimed on the Proof-of-Coherence pairing and on the block-hash-as-Odù-Seed property, not on the word WaterChain. |
| AevCoin | aevcoin.com, reported as a scam by four third-party trackers | 2021-11-24 | Wayback CDX capture 20211124184853 for aevcoin.com, HTTP 404 | This document states the canonical identity with its owner, ORCID and repository so that searches for the name resolve to the estate and to the dated designation. |
| AEV | Aboitiz Equity Ventures, a Philippine listed equity | not established | tradersunion.com quote page | The ticker is used only in a cryptographic-currency context, which is the context in which the estate publishes. |
| aevov.com | this estate | 2025-01-12 | Wayback CDX capture 20250112072820 | Brand continuity for the credential. |
| AevCoin with ticker AEV, public | this estate | 2025-11-20T08:13:19Z | aevov/aev-dev commit 9d5a01190d4b48ca17412b6c73997ae648df875b | The dated public floor for the name and ticker; the WaterChain word in the same file enters one commit later in the document set and is renamed across the tree on 2025-12-02. |

The estate's earliest dated public record of the name AevCoin with the ticker AEV is
2025-11-20T08:13:19Z, at commit 9d5a0119 in [aev-dev](https://github.com/aevov/aev-dev). The
earliest dated public record of the brand domain is 2025-01-12. The claim made here is not to
the words. It is to this specific combination: a Proof-of-Coherence ledger, a fixed
21,000,000-unit credential with a 210-epoch halving, and a block hash that is an address in a
256-coordinate knowledge space, designated in writing before 2026-12-12.

## 12. Implementation status

Stated at the level of what a reviewer can check.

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

The roadmap item that converts this paper into running code is a single named change: bind the
ledger's transaction authorisation to the estate's existing record layer, so a WaterChain
transaction carries a BIP-340 Schnorr signature over its signed span with an ML-DSA-65 companion
signature, and replace the floating-point balance fields with fixed-width integers at 6
decimals. Both are mechanical once the constants in section 2 are fixed, and the first is the
one that makes the durability claims in section 10 true of a running system instead of true of a
specification.

## 13. Superseded identities

Each row is a description the estate published, dated to its own document, and marked with what
this designation changes. They are kept visible rather than deleted, because the date on which
each was stated is part of the prior-art record.

| Reference | Stated in | Date of that statement | Supply | Decimals | Consensus name | Standing after 2026-12-12 |
|---|---|---|---|---|---|---|
| WEB4-2025-12-02 | aevov/Aevov-Web3, AEVOV-WEB4-ARCHITECTURE-PAPER.md §5.1 | 2025-12-02 | 1,000,000,000 AEV fixed | 18 | Proof-of-Contribution (PoC) | superseded on supply, decimals, block interval (10 s there, 6 s here) and consensus name; the §8.2 block structure is retained as prior art |
| REWARDS-2025-11-20 | aevov/aev-dev, aevovop/REWARDS_WATERCHAIN.md:64-68 | 2025-11-20 | determined by reward distribution and inflationary | 8 | not named | superseded on supply model and decimals; the multiplier, band, fee, lock and cooldown tables there remain the reference configuration of the credential calculator |
| AUF-ECOLOGY | aevov/afolabi-unified-framework, RESONANT_ECONOMY.md:67-90 | 2026 | anti-inflationary, coherence is conserved | not stated | Proof-of-coherence | retained as the governing economic model; the mint and burn conditions there are adopted in section 4, and the spelling AEVCoin is retired in favour of AevCoin |
| DRAFT-AVC | an internal working draft of the estate whitepaper, ecosystem currency line | 2026 | not stated | not stated | not named | withdrawn; AVC is not a second currency, it was a ticker variant of AevCoin in a draft that was never published |

## 14. What this document does not claim

- It does not claim that Proof-of-Work, Proof-of-Stake, BIP-340, secp256k1, ML-DSA or the Ifá
corpus are inventions of this estate. The consensus critique is a delineation against published
mechanisms, and the record layer is a use of published standards. The Ifá and Yorùbá material
cited in section 7 and in the CSR link is a tradition this framework builds on and credits, not
a resource it owns.
- It does not publish an address, a genesis block, a validator handshake, a routing mechanism or
a network interface. Those remain in specifications whose disclosure is a separate decision.
- It states no price, no offering, no distribution to purchasers and no projection of value.
Where an earlier working document contained earning estimates, they are superseded by this paper
and are not reproduced.
- It does not claim the ledger is live. Section 12 states what exists as code and what is
  absent.
- It does not correct the older documents in place. Their repositories remain as published, and
this paper is the record of what changed and when.

## 15. Provenance chain

| Date | Record | What it establishes |
|---|---|---|
| 2025-01-12 | aevov.com, first archived capture, Wayback CDX 20250112072820 | brand continuity for the credential |
| 2025-11-20T08:02:10Z | [aev-dev](https://github.com/aevov/aev-dev), commit 5d87e73 adds aevovop/internal/consensus/ | producer selection ordered by measured standing, in code |
| 2025-11-20T08:13:19Z | [aev-dev](https://github.com/aevov/aev-dev), commit 9d5a0119 adds the rewards and WaterChain subsystem | earliest dated public use of the name with the ticker AEV |
| 2025-12-02T09:18:20Z | [Aevov-Web3](https://github.com/aevov/Aevov-Web3), first commit of AEVOV-WEB4-ARCHITECTURE-PAPER.md | the 1,000,000,000 and 18-decimal identity superseded in section 13, and the block structure cited in section 3 |
| 2025-12-02T09:49:02Z | [aev-dev](https://github.com/aevov/aev-dev), commit 3a198318 renames blockchain to WaterChain across the tree | the dated public entry of the ledger name |
| 2026-05-19T09:11:30Z | [Afolabi-LBM-170B-Lattice](https://github.com/aevov/Afolabi-LBM-170B-Lattice), repository created | lattice substrate claims predating the token designation |
| 2026-06-04T20:43:04Z | [auf-papers](https://github.com/aevov/auf-papers), commit bdaa4c5 uploads Cultural_Structural_Resonance.pdf | the CSR archive whose timestamp claim section 10 depends on |
| 2026-12-06T21:46:48Z | [quantum-lattice-cryptography](https://github.com/aevov/quantum-lattice-cryptography), repository created | the public home of the record layer named in section 12 |
| 2026-12-12 | this designation, [aevov/aevcoin](https://github.com/aevov/aevcoin) | the canonical AevCoin 1.0 identity and the WaterChain definition |
| 2026-12-13 | cross-link to [cultural-structural-resonance](https://github.com/aevov/cultural-structural-resonance), commit `64fd171` | the `.aevGR` format record section 10 cites, read 2026-12-13T01:57Z |

Published records:
- [Quantum Mirror Theory](https://doi.org/10.5281/zenodo.18407686)
- [Resonance Physics](https://doi.org/10.5281/zenodo.18913463)
- [Sentience Physics](https://doi.org/10.5281/zenodo.19226422)
- [BLOOM XAI](https://doi.org/10.5281/zenodo.19244983)

Framework repositories:
- [auf-papers](https://github.com/aevov/auf-papers)
- [afolabi-unified-framework](https://github.com/aevov/afolabi-unified-framework)
- [acl-3.0](https://github.com/aevov/acl-3.0)
- [quantum-web-standards](https://github.com/aevov/quantum-web-standards)
- [quantum-internet](https://github.com/aevov/quantum-internet)
- [quantum-lattice-cryptography](https://github.com/aevov/quantum-lattice-cryptography)
- [philosophy-of-intelligence](https://github.com/aevov/philosophy-of-intelligence)
- [bitcoin-node](https://github.com/aevov/bitcoin-node)
- [opensi](https://github.com/aevov/opensi)

Code read for this paper:
- [aev-dev](https://github.com/aevov/aev-dev)
- [Aevov-Web3](https://github.com/aevov/Aevov-Web3)

Estate surfaces:
- [aevcoin on the Hub](https://huggingface.co/spaces/wpwakanda/aevcoin)
- [auf-library](https://huggingface.co/spaces/wpwakanda/auf-library)
- [laws-of-sentience](https://huggingface.co/spaces/wpwakanda/laws-of-sentience)
- [quantum-typesafety](https://huggingface.co/spaces/wpwakanda/quantum-typesafety)
- [aevov-site](https://huggingface.co/spaces/wpwakanda/aevov-site)

Identity:
- [ORCID 0009-0002-9146-2587](https://orcid.org/0009-0002-9146-2587)

Every code anchor in this paper is in a public repository and was read at the commit stated.
Section 12's evidence column gives file and line; a reviewer can open each one and count the
same thing.

Babatope Afolabi · 2026-12-12
