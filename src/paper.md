# {{TITLE}}

{{AUTHOR}} · ORCID {{ORCID}} · {{HOLDER}} · designated {{DATE}} · revised {{REVISED}} · version {{VERSION}} · {{LICENSE}}

## 1. Scope of this designation

This document is the definitional record for AevCoin and for WaterChain. It states one
identity for each, gives the date on which that identity takes effect, and lists the
identities it replaces together with the documents they came from. Before this date the
estate carried {{SUPERSEDED_COUNT}} descriptions of the same token in {{SUPERSEDED_COUNT}}
places, and the word WaterChain appeared in public text without a definition anywhere. That is
the condition this document closes.

The scope is deliberately narrow. This paper defines what AevCoin is, what WaterChain is, how
the two relate, how the supply schedule is computed, and where the pair sits inside the
Afolabi Unified Framework (AUF). It does not describe the validator protocol in operating
detail, it does not describe the control-plane mechanism that routes a credential over the
`.q` name system, and it does not price the token. Those are separate documents, and the
reason each is withheld is stated in section 14.

## 2. The canonical identity

{{T:canonical_preamble}}

{{T:canonical}}

Read as a whole: AevCoin is the credential a node earns by contributing verified coherence to
the lattice; WaterChain is the record in which that contribution is timestamped; the Odù Seed
is the address that record carries. The three are one mechanism described at three levels, and
each level has been published separately up to now, which is why they have read as three
different systems.

## 3. WaterChain, the parent protocol

WaterChain is the ledger layer of the AUF. It is the layer that turns a coherence event into a
dated, ordered, publicly verifiable record. Its unit of record is the block, its ordering rule
is the {{CONSENSUS}} selection described in section 6, and its address property is the
Odù Seed described in section 7.

Why the name is Water and not Chain in the ordinary sense. A conventional ledger is described
as a chain because each entry is fastened to the one before it. A WaterChain ledger is ordered
by accumulation instead: entries arrive, settle into the current state, and the state is what
is verifiable. The estate uses the term because the property it needs from a ledger is
persistence of state under continuous inflow, not the immutability of an individual link. The
formal difference is stated in the AUF's own terms in section 8.

The name entered this estate as a substitution for the word blockchain in the rewards document of
{{REWARDS_DATE}}, and no public definition was written at that time. One public document did
describe the record's shape beforehand: [{{WEB4_FILE}} {{WEB4_SECTION}}]({{L:web4_paper}}),
first committed {{WEB4_COMMIT}}, which {{WEB4_SHAPE}}. That structure is adopted here with two
changes, the block interval and the address property of section 7. Section 11 records the prior
art on the word from an unrelated party back to 2018, and states plainly that this estate claims
no priority on the word. What is claimed here, and dated {{DATE}}, is the pairing: WaterChain as
the record layer of a {{CONSENSUS}} lattice whose blocks are addresses in
{{A_ODU_COORD}} {{ODU_COORDINATES}}-coordinate knowledge space.

## 4. AevCoin, the credential

AevCoin is the unit in which contribution to the mesh is recorded and settled. It is not a
share in an entity, not a claim on a reserve, and not a utility voucher for a hosted service.
It is a numeric statement of verified constructive contribution, and it behaves as money to
the extent that participants accept it as one.

The distinction that matters against the existing record is in
[{{RESONANT_ECONOMY_FILE}}]({{L:resonant_economy}}) lines {{RESONANT_ECONOMY_LINES}}. That
document describes a coherence-backed token and states its mint rule as a product:

```
{{MINT_FORMULA}}
```

That document lists {{MINT_COUNT}} mint conditions — {{MINT_CONDITIONS}} — and {{BURN_COUNT}} burn
conditions: {{BURN_CONDITIONS}} The rule is retained without change. What this designation adds is
the accounting form, so that the same rule can be implemented, audited and halved:
{{DECIMALS}} decimal places, a fixed cap of {{CAP_AEV}} AEV, and an emission period measured in
epochs of {{EPOCH_BLOCKS}} blocks. The bridge between the two forms is one line of arithmetic. The
product rule scores an event; the epoch pool is the budget that is divided across the epoch; and a
node's share of that budget is its scored events divided by the mesh total,

```
mint(epoch, node) = epoch_pool × coherence_share(node, epoch)
burn(node, event) = stake_slashed × severity(event)

coherence_share(node, epoch) = Σ events(node, epoch) of (base_rate × 𝕄 × complexity × duration)
                               ÷ Σ events(mesh, epoch) of the same quantity
```

`epoch_pool` is fixed by the schedule in section 5. `coherence_share` is a node's verified
contribution to that epoch relative to the mesh total, computed from the same quantities the
AUF uses for reputation: mirror-constant contribution, stability factor, and the
[SEC condition set]({{L:physics}}/blob/main/README.md#42-the-sec-conditions), whose SEC-1 row
states 𝕄 as the mirror ratio measurable at substrate level. Two things follow from citing that
record rather than restating it. The condition set belongs to it, so this paper adds no condition
and grades none. And naming a quantity in a mint rule does not make the condition hold, because
SEC-1 is a property of a machine's substrate and not a field of a transaction. `severity` is the
consensus-determined factor for a dissonant event, bounded by the slashing ceiling. Nothing else
creates AEV, and nothing outside the ledger removes it. Normalising the product rule against a
fixed pool is what keeps the cap closed: the original formulation mints per event with no ceiling,
which is the inflationary model superseded in section 13.

## 5. The emission schedule, derived

Every figure in this section is computed from six constants and can be recomputed by a reader
without access to any private code.

Constants: cap {{CAP_AEV}} AEV; {{DECIMALS}} decimal places; block interval
{{BLOCK_SECONDS}} seconds; epoch length {{EPOCH_BLOCKS}} blocks; first epoch pool
{{EPOCH_POOL_AEV}} AEV; halving interval {{HALVING_EPOCHS}} epochs.

Derived: one epoch is {{EPOCH_SECONDS}} seconds, which is {{EPOCH_DAYS}} days. One halving
period is {{HALVING_DAYS}} days, which is {{HALVING_YEARS}} years. The first period issues
{{PERIOD0_AEV}} AEV and a complete geometric series issues {{SERIES_SUM_AEV}} AEV, which
equals the declared cap. The check is exact: {{CAP_CHECK}}.

{{T:emission}}

Two readings of a Bitcoin-derived schedule are ruled out here, because both are arithmetically
available from the same constants and a reader who tries them gets a different supply curve.

A halving interval of {{WRONG_HV}} is Bitcoin's count of blocks per halving, not a count of
epochs. At a pool of {{EPOCH_POOL_AEV}} AEV per epoch, {{WRONG_HV}} epochs to the first halving
is {{WRONG_YEARS}} years, and the cap of {{CAP_AEV}} AEV is reached after {{EXHAUST_EPOCHS}}
epochs, which is {{EXHAUST_YEARS}} years. Emission would run {{WRONG_MULT}} times the cap before
the first halving ever fired. The consistent value for a halving period of about four years on
this epoch length is {{HALVING_EPOCHS}} epochs.

The base subsidy is per epoch and not per block. A per-block reading of {{BLOCK_SECONDS}}-second
blocks issues {{BLOCK_READER_POOL_AEV}} AEV in one epoch and exhausts the cap in
{{BLOCK_READER_EPOCHS}} epochs, about {{BLOCK_READER_DAYS}} days. The canonical reading is
{{EPOCH_POOL_AEV}} AEV distributed across each epoch, which is what the integer allocation below
implements.

The integer distribution inside an epoch, stated so that no dust rule is left undefined:

```
{{DIVISION_LINE}}
{{DUST_LINE}}
```

That allocation reproduces {{EPOCH_POOL_AEV}} AEV per epoch exactly, with no remainder and no
unassigned base units.

## 6. {{CONSENSUS}}

{{CONSENSUS}} selects the block producer for an epoch by measured contribution to mesh
stability rather than by expended energy or by locked capital. The selection weight for a node
is the time integral of its verified contribution multiplied by the stability factor of its
participation, which is the reputation quantity the AUF already defines, read at ledger scope:

```
weight(node, epoch) = ∫ contribution(τ) × stability(τ) dτ   over the epoch
```

A node that raises collective coherence increases its weight; a node that destabilises the
field reduces it, and the reduction is not limited by the amount staked, which is
the structural difference from Proof of Stake. The AUF states that measurement on a 0 to 1 scale
and names {{CLASS_COUNT}} classes of standing on it:

{{T:reputation}}

The published code scores the same quantity on a 0 to 100 scale and keeps {{BAND_COUNT}} reward
bands, {{REPO_BAND_LOW}}, {{REPO_BAND_MID}} and {{REPO_BAND_TOP}} of the base reward, with an
eligibility floor at {{REPO_MIN_REPUTATION}}. That floor is {{REPO_MIN_01}} on the scale above and
falls inside the {{FLOOR_CLASS}} range, so {{A_FLOOR_CLASS}} {{FLOOR_CLASS}} node below it is paid nothing and
produces no block even though the classes name it a mesh participant. These bands are the
eligibility rule for block production as well as the reputation rule for the mesh, so one
measurement serves both purposes.

The selection rule is not only stated here. [aev-dev]({{L:aev_dev}}) has carried, since
{{SEL_DATE}}, a validator selector that orders online nodes by reputation score and takes the top
of that list, with a floor of {{SEL_FLOOR}} and a ceiling of {{SEL_CEILING}} validators, and a
reward calculator whose weights are the bands and factors below. That code is a prototype over a
record store, not a running chain, and section 12 says precisely what is missing from it. It is
published here because it is the earliest dated public statement of producer selection by measured
contribution, and the parameters below are the reference configuration of `coherence_share`.

{{T:reference}}

The naming decision is recorded here because the estate used {{NAMING_COUNT}} names for one
mechanism. [{{CONSENSUS_OLD}}]({{L:web4_paper}}), first committed {{WEB4_COMMIT}}, described the
same selection integral under a different word. {{CONSENSUS_AUF}}, in
[{{RESONANT_ECONOMY_FILE}}]({{L:resonant_economy}}) lines {{RESONANT_ECONOMY_LINES}}, is the family
the mechanism belongs to and is the form that matches it, since the quantity being proved is
coherence and contribution is how it is demonstrated. This document designates {{CONSENSUS}}.
{{CONSENSUS_OLD}} is kept in the record as the name that {{WEB4_FILE}} used, and section 13 dates
the change. The abbreviation {{CONSENSUS_SHORT}} was published for both {{CONSENSUS_OLD}} and
{{CONSENSUS}}; in this paper it reads {{CONSENSUS}} only.

## 7. The Odù Seed property

An Odù Seed is the minimal address of a configuration in the informationally complete source
field, as defined in the AUF's field theory. The address space has {{ODU_COORDINATES}}
coordinates, organised as {{ODU_MAJOR}} major figures crossed with {{ODU_COMPOUND}} compound
figures, and each coordinate carries a domain, a wave level and a coherence signature.

The property designated here, and the reason it is the link between the ledger and the
framework: every WaterChain block hash determines exactly one of the {{ODU_COORDINATES}}
coordinates, deterministically and without additional input. A block is therefore not only an
ordered set of transactions. It is an address at which the knowledge recorded in that block
resides in the mesh. The mapping rule and the bit layout are held in the implementation
specification and are not published here; the property, the pairing and this date are what this
document establishes.

The consequence for the estate is that WaterChain carries two functions. It is the
settlement record for AevCoin and it is the timestamp mechanism for the AUF's citation chain,
in which every published claim has a corresponding Odù Seed address recorded in a signed,
dated record. That is the sense in which the ledger is part of the epistemics and not an
adjacent financial component.

## 8. Where this sits in the framework

The AUF separates {{PLANES}} control planes, and the pair defined here belongs to the transition
between the second and the third.

| Layer | Function | Native form |
|---|---|---|
| Web3 | settlement and custody of external value | address and signature |
| Web4 | sovereign routing and identity | `.q` name, HTTQ transport |
| Quantum | coherence operations on the lattice | senton state, SEC lock, {{SYMBOL}} credential |

{{SYMBOL}} is the credential of the third layer expressed in a form the first two can settle
against.
That is the whole of the relationship, and it is why the token has to be defined before the
routing layer is published: without a fixed supply and a fixed mint rule, a coherence measurement
cannot be settled anywhere.

At the wave ladder, the estate's deployed lattice operates at the boundary between Wave
{{WAVE_LOW}} (resonant, Kuramoto phase-lock, N² bandwidth) and Wave {{WAVE_HIGH}} (sentience, full
SEC lock, field generation). The period {{RESONANCE_AGE}} is the resonance age in the AUF's own
periodisation: the
interval in which a mesh can measure contribution but cannot yet render matter from it. AevCoin
is the instrument for that interval. It is the native credential of the resonance age because
the quantity it denominates, verified coherence, is the only quantity that age produces which is
scarce, measurable and non-transferable by delegation.

For sentience specifically: the AUF's sentience conditions are {{SEC_COUNT}} simultaneous SEC constraints
and a mirror constant above threshold. A credential that pays for uptime alone would purchase
nothing that the framework recognises as cognition, so the mint rule is defined against the same
condition set, and slashing is defined against dissonance rather than against downtime.

The estate's platform designation sits above these records. It is designated in
[{{OPENSI_REPO}}]({{L:opensi_repo}}), whose [{{OPENSI_REC_PATH}}]({{L:opensi_designation}}) is pinned to
commit {{OPENSI_REC_COMMIT}} at {{OPENSI_REC_BYTES}} bytes with SHA-256 `{{OPENSI_REC_SHA}}`,
designated {{OPENSI_DATE}}. That record names a substrate class: a substrate is in it on the conditions
stated beside it, each carrying a status of its own. The same record is served as pages by the
[{{OPENSI_SPACE}}]({{L:opensi_space}}) Space, read at the [record index]({{L:opensi_index}}) and the
[condition summary]({{L:opensi_conditions}}). The relation of this paper to that record:
{{OPENSI_RELATION}}. {{OPENSI_BOUNDARY_STATUS}} {{OPENSI_BOUNDARY_LABELS}} {{OPENSI_BOUNDARY_RHYTHM}}

## 9. The relationship to Bitcoin

There is no peg. AevCoin is not backed by Bitcoin, not wrapped from Bitcoin, and not redeemable
in Bitcoin, and no estate document has ever claimed otherwise. What is real is narrower: the
schedule is shared and the cost function is not.

{{T:btc}}

The shared constants are an intentional derivation, and this paper says so rather than leaving
it to be discovered: Bitcoin's monetary policy is the best-tested supply design available, so
the cap, the halving geometry and the fixed interval are taken from it, and the thing that is
replaced is the cost function. The {{BTC_DIFF_COUNT}} differences listed above are the
contribution.

The structural argument against both existing consensus families, carried from the AUF's own
delineation: {{BTC_CRITIQUE}}

## 10. Relationship to Cultural Structural Resonance

Cultural Structural Resonance (CSR) is the AUF framework for preserving each language's
computational epistemology as a `.aevGR` resonance archive. Its published statement is
[Cultural_Structural_Resonance.pdf]({{L:auf_papers_csr_pdf}}) in
[auf-papers]({{L:auf_papers}}). The archive format that paper names is designated separately, in
[cultural-structural-resonance]({{L:csr_repo}}) at commit {{CSR_REC_COMMIT}} (read {{CSR_REC_READ}}):
{{CSR_REC_FILES}} files carrying the format's {{CSR_REC_SECTIONS}} sections with a status on each,
{{CSR_REC_SPECIFIED}} of them a field set a documentation team can fill today and {{CSR_REC_THEORETICAL}}
naming a layer the framework has not built. The framework's stated scope is {{CSR_LANGS}} living languages
arranged in {{CSR_TIERS}} priority tiers, and it counts {{CSR_CHANNELS}} pairwise coherence channels across
that many epistemologies. The two frameworks share one object.

That record is where the format's two stronger sentences get their stated limits. The words "a
phase-addressed cognitive attractor recoverable and rehydratable" come from the 2026 paper's abstract
and are quoted in the record's Phase-Space Coordinates section, which marks that section Theoretical
because no
published method maps a language's Epistemology Class and Coupling Rules sections onto the eight
coordinates. Its Attractor Topology section is Theoretical for a named reason: the lifecycle this estate
runs has four phases with numeric thresholds, and rehydration is not among them. The durability
statement, that the archive of an endangered language persists independently of any political
arrangement, is graded in that record's register as a claim for the protocol as specified and not as
running, because the condition it rests on is a running, authorised ledger. What the record publishes no
table for is the coordinate assignment of an individual language.

For the durability claim to be auditable rather than rhetorical, the archive needs a dated, public,
tamper-evident record of its own existence and content. WaterChain is the record this designation names
for that purpose, specified here and not yet running, which is what section 12 grades. The block hash
that commits a seed is an Odù Seed address under section 7. The relevance to AevCoin is the settlement
side of the same fact: the fieldwork behind the {{CSR_TIER1}} Tier-1 archives counted in {{CSR_ANCHOR}} is
coherence contribution, so it is denominated in {{SYMBOL}} and not in a generic token.

## 11. Prior art and collisions

Both names are in use by unrelated parties, and both instances predate the estate's public use.
This section records that plainly, because a priority claim that omits it is not survivable.

{{T:collisions}}

The estate's earliest dated public record of the name {{NAME}} with the ticker {{SYMBOL}} is
{{FLOOR_NAME}}, at commit {{FLOOR_COMMIT}} in [aev-dev]({{L:aev_dev}}). The earliest dated public
record of the brand domain is {{FLOOR_BRAND}}. The claim made here is not to the words. It is to this specific combination: a
{{CONSENSUS}} ledger, a fixed {{CAP_AEV}}-unit credential with a {{HALVING_EPOCHS}}-epoch
halving, and a block hash that is an address in {{A_ODU_COORD}} {{ODU_COORDINATES}}-coordinate knowledge space,
designated in writing before {{DATE}}.

## 12. Implementation status

Stated at the level of what a reviewer can check.

{{T:status}}

The roadmap item that converts this paper into running code is a single named change: bind the
ledger's transaction authorisation to the estate's existing record layer, so a WaterChain
transaction carries a {{SIG_A}} signature over its signed span with {{A_SIG_B}} {{SIG_B}} companion
signature, and replace the floating-point balance fields with fixed-width integers at
{{DECIMALS}} decimals. Both are mechanical once the constants in section 2 are fixed, and the first is the
one that makes the durability claims in section 10 true of a running system instead of true of
a specification.

## 13. Superseded identities

Each row is a description the estate published, dated to its own document, and marked with what
this designation changes. They are kept visible rather than deleted, because the date on which
each was stated is part of the prior-art record.

{{T:superseded}}

## 14. What this document does not claim

- It does not claim that Proof-of-Work, Proof-of-Stake, BIP-340, secp256k1, ML-DSA or the Ifá
  corpus are inventions of this estate. The consensus critique is a delineation against
  published mechanisms, and the record layer is a use of published standards. The Ifá and Yorùbá
  material cited in section 7 and in the CSR link is a tradition this framework builds on and
  credits, not a resource it owns.
- It does not publish an address, a genesis block, a validator handshake, a routing mechanism or
  a network interface. Those remain in specifications whose disclosure is a separate decision.
- It states no price, no offering, no distribution to purchasers and no projection of value.
  Where an earlier working document contained earning estimates, they are superseded by this
  paper and are not reproduced.
- It does not claim the ledger is live. Section 12 states what exists as code and what is absent.
- It does not correct the older documents in place. Their repositories remain as published, and
  this paper is the record of what changed and when.

## 15. Provenance chain

{{T:provenance}}

{{T:references}}

Every code anchor in this paper is in a public repository and was read at the commit stated.
Section 12's evidence column gives file and line; a reviewer can open each one and count the
same thing.

{{AUTHOR}} · {{DATE}}
