#!/usr/bin/env python3
"""A hash has no key and no inverse. Nothing decrypts a SHA-256.

Every digest printed here that has a published test vector is checked against
it in the program, so this file is verifying itself and not just printing.

Run:  python3 a_hash_is_not_encryption_py.py
"""

import hashlib

# NIST's published SHA-256 test vectors -- the values the whole world agrees on.
# An answer key holding one of these is checking the program, not recording an
# accident of this machine.
VECTORS = {
    b"": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    b"abc": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
}

# The ten passwords that top every breach list. Not a dictionary -- ten strings.
GUESSES = ["123456", "password", "123456789", "qwerty", "abc123",
           "letmein", "monkey", "dragon", "111111", "iloveyou"]


def bits(b: bytes) -> str:
    return "".join(f"{x:08b}" for x in b)


def main() -> None:
    print("1. ANY INPUT, ALWAYS THE SAME SIZE OUT")
    for data in (b"", b"abc", b"a" * 1_000_000):
        d = hashlib.sha256(data).digest()
        shown = repr(data) if len(data) < 20 else f"{len(data):,} bytes of 'a'"
        print(f"   sha256({shown:<24}) -> {len(d)} bytes, {len(d) * 8} bits")
    print("   A megabyte and an empty string land in the same 32 bytes.")
    print("   So the input cannot be 'in there' -- there is nowhere for it to be.")
    print()

    print("2. AND IT AGREES WITH THE PUBLISHED VECTORS")
    for data, expected in VECTORS.items():
        got = hashlib.sha256(data).hexdigest()
        verdict = "matches the NIST vector" if got == expected else "DOES NOT MATCH"
        print(f"   sha256({data!r:<7}) = {got[:32]}...  {verdict}")
    print()

    print("3. THERE IS NO SECOND FUNCTION")
    print("   Encryption is a PAIR, and both halves take a key:")
    print("       encrypt(key, message) -> ciphertext")
    print("       decrypt(key, ciphertext) -> message")
    print("   Hashing is one function, and it takes no key at all:")
    print("       sha256(message) -> digest")
    print("   There is no sha256_decrypt. Not 'it is hard'; it does not exist,")
    print("   and could not: 2^256 digests cannot address every possible input.")
    print()

    print("4. ONE BIT IN, HALF THE BITS OUT")
    a = hashlib.sha256(b"the quick brown fox").digest()
    b = hashlib.sha256(b"the quick brown fox" [:-1] + b"y").digest()
    flipped = sum(x != y for x, y in zip(bits(a), bits(b)))
    print(f"   sha256(b'...fox') = {a.hex()[:48]}...")
    print(f"   sha256(b'...foy') = {b.hex()[:48]}...")
    print(f"   bits that differ: {flipped} of 256 ({100 * flipped / 256:.0f}%)")
    print("   One letter changed and the digest has nothing in common with the")
    print("   old one. That is the avalanche property, and it is why a digest is")
    print("   a fingerprint: no partial credit, no 'close'.")
    print()

    print("5. BUT A HASH ON ITS OWN HIDES NOTHING, BECAUSE ANYONE CAN HASH A GUESS")
    stolen = hashlib.sha256(b"letmein").hexdigest()
    print(f"   stolen from a database:  {stolen}")
    print("   The attacker cannot reverse it. They do not need to:")
    for guess in GUESSES:
        if hashlib.sha256(guess.encode()).hexdigest() == stolen:
            print(f"   guess {guess!r:<12} -> MATCH, after {GUESSES.index(guess) + 1} tries")
            break
        print(f"   guess {guess!r:<12} -> no")
    print("   Ten tries, on a list anybody can download. A real one runs billions")
    print("   per second on a GPU. 'The passwords were hashed' is not a defence;")
    print("   it is the beginning of a sentence -- see chapter 08.")
    print()

    print("6. THE THREE PROPERTIES ARE THREE DIFFERENT CLAIMS")
    print("   preimage        : given d, find any m with hash(m) = d")
    print("   second preimage : given m1, find m2 != m1 with the same hash")
    print("   collision       : find ANY m1 != m2 that hash alike")
    print("   Collision is much easier than the other two, for every hash, always --")
    print("   the birthday bound. Work needed, roughly:")
    # Digest sizes are fixed by each standard, so they are constants, not a
    # question for this machine -- and md5 is not constructible on a FIPS build.
    for name, n in (("md5", 128), ("sha1", 160), ("sha256", 256)):
        print(f"   {name:<7} {n:>3}-bit digest:  preimage 2^{n}, collision 2^{n // 2}")
    print("   That is why MD5 is 'broken' (collisions are found in seconds) and")
    print("   still resists preimages -- both true, and not a contradiction.")


if __name__ == "__main__":
    main()
