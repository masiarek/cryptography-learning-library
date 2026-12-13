# 13_Frontier — The frontier — what is actually here yet

**Level:** 301 · deep dive

Three things get talked about as though they had arrived, and they are at three very different stages. This chapter's job is to say which is which, honestly, and to separate what is standardised and deployable from what is a research programme.

- **Post-quantum** — standardised (ML-KEM and ML-DSA, FIPS 2024) and already shipping in TLS. The urgency is *harvest now, decrypt later*: traffic recorded today, opened when a machine exists.
- **Zero-knowledge proofs** — deployed, in a narrow set of places, and genuinely doing what it says.
- **Fully homomorphic encryption** — real, correct, and still orders of magnitude too slow for most of what it is pitched for. Do not confuse it with *partially* homomorphic encryption, which does one operation and has counted votes for years: [ElGamal by hand](../07_Public_Key/elgamal_by_hand/README.md) adds two encrypted numbers with p = 23.

## The pages

| # | Page | The question it answers | Status |
|---|---|---|---|
| 1 | [Post-quantum](post_quantum/README.md) | What is a quantum computer supposed to break, and what does it not touch? | *planned* |

Every page above is a plan until its row says written; see [ROADMAP.md](../ROADMAP.md).

## The through-line

**Ask what is standardised, what is deployed, and what is a demo.** All three get the same press release.
