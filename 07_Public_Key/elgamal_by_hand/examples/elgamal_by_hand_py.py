#!/usr/bin/env python3
"""ElGamal by hand: multiply two locks, and the numbers inside them add.

Every number is small enough to check on paper, and every claim the program
prints is also asserted, so this file checks itself and does not just print.
The keys and nonces are fixed on purpose: a recorded answer key cannot hold
random values. A real system draws them fresh from a CSPRNG every time.

DO NOT USE THIS FOR ANYTHING REAL. p = 23 hides nothing (section 9 recovers
the key in four tries). Use HPKE (RFC 9180) or libsodium's crypto_box to
encrypt, and an audited system such as ElectionGuard to count encrypted votes.

Run:  python3 elgamal_by_hand_py.py
"""

P = 23  # the modulus: a prime, P = 2*Q + 1
Q = 11  # the number of distinct powers of G
G = 4   # the generator

SECRET_X = 3  # the private key
H = pow(G, SECRET_X, P)  # the public key


def lock(m: int, r: int) -> tuple[int, int]:
    """Exponential ElGamal: (g^r, g^m * h^r). The nonce r must never repeat."""
    return pow(G, r, P), pow(G, m, P) * pow(H, r, P) % P


def unmask(c: tuple[int, int], x: int) -> int:
    """Strip the mask h^r = a^x off b, leaving g^m."""
    a, b = c
    mask = pow(a, x, P)
    return b * pow(mask, -1, P) % P


def count_powers(gm: int) -> int:
    """Which power of G is gm? Fine for small totals; impossible for big ones."""
    for m in range(Q):
        if pow(G, m, P) == gm:
            return m
    raise ValueError(f"{gm} is not a power of {G}")


def times(c1: tuple[int, int], c2: tuple[int, int]) -> tuple[int, int]:
    return c1[0] * c2[0] % P, c1[1] * c2[1] % P


def main() -> None:
    print("1. THE PUBLIC NUMBERS")
    powers = [pow(G, k, P) for k in range(Q + 1)]
    print(f"   p = {P} (a prime, = 2 x {Q} + 1), g = {G}")
    print("   Powers of g, mod p:")
    print("   k     " + " ".join(f"{k:>3}" for k in range(Q + 1)))
    print("   g^k   " + " ".join(f"{v:>3}" for v in powers))
    assert powers[Q] == 1 and len(set(powers[:Q])) == Q
    print(f"   g^{Q} = 1, so the powers repeat after exactly {Q} steps.")
    print(f"   Exponents only matter mod {Q}; that will be the limit in section 7.")
    print()

    print("2. A KEY PAIR")
    print(f"   secret key x = {SECRET_X}")
    print(f"   public key h = g^x = {G}^{SECRET_X} mod {P} = {H}")
    assert H == 18
    print("   Anyone may know p, g and h. Only the key holder knows x.")
    print()

    print("3. LOCK TWO NUMBERS: c = (g^r, g^m * h^r)")
    m1, r1, m2, r2 = 2, 5, 3, 7
    c1, c2 = lock(m1, r1), lock(m2, r2)
    for m, r, c in ((m1, r1, c1), (m2, r2, c2)):
        print(f"   m = {m}, nonce r = {r}:  a = {G}^{r} = {c[0]:>2};  "
              f"b = {G}^{m} * {H}^{r} = {pow(G, m, P)} * {pow(H, r, P)} "
              f"mod {P} = {c[1]:>2}  ->  {c}")
    assert (c1, c2) == ((12, 2), (8, 16))
    print("   a is the sender's half of a Diffie-Hellman exchange; h^r is the")
    print("   shared secret, used once as a mask over g^m.")
    print()

    print("4. OPEN ONE LOCK WITH THE SECRET KEY")
    a, b = c1
    mask = pow(a, SECRET_X, P)
    inv = pow(mask, -1, P)
    gm = unmask(c1, SECRET_X)
    print(f"   mask = a^x = {a}^{SECRET_X} mod {P} = {mask}   (the same h^r the sender used)")
    print(f"   divide it out: {mask}^-1 mod {P} = {inv}, and {b} * {inv} mod {P} = {gm}")
    print(f"   {gm} = {G}^{count_powers(gm)}, so the locked number was {count_powers(gm)}.")
    assert count_powers(gm) == m1
    print()

    print("5. MULTIPLY THE LOCKS, AND THE NUMBERS ADD")
    total = times(c1, c2)
    print(f"   {c1} x {c2} = ({c1[0]} * {c2[0]} mod {P}, {c1[1]} * {c2[1]} mod {P}) = {total}")
    gm = unmask(total, SECRET_X)
    print(f"   open it: mask = {total[0]}^{SECRET_X} mod {P} = {pow(total[0], SECRET_X, P)}, "
          f"unmasked = {gm} = {G}^{count_powers(gm)}")
    print(f"   so the total is {count_powers(gm)}, and neither lock was opened to get it.")
    assert count_powers(gm) == m1 + m2
    fresh = lock(m1 + m2, r1 + r2)
    print(f"   Why: g^2 h^5 x g^3 h^7 = g^(2+3) h^(5+7). The product IS the lock of")
    print(f"   {m1 + m2} with nonce {r1 + r2}: lock({m1 + m2}, {r1 + r2}) = {fresh}, the same pair.")
    assert fresh == total
    print()

    print("6. WHY m GOES IN THE EXPONENT")
    t1 = (pow(G, r1, P), m1 * pow(H, r1, P) % P)  # textbook ElGamal: m * h^r
    t2 = (pow(G, r2, P), m2 * pow(H, r2, P) % P)
    product = times(t1, t2)
    opened = unmask(product, SECRET_X)
    print(f"   Textbook ElGamal locks m itself, as (g^r, m * h^r): {t1} and {t2}.")
    print(f"   Their product {product} opens to {opened}: {m1} x {m2}, not {m1} + {m2}.")
    assert opened == m1 * m2
    print("   Putting g^m in place of m turns that multiplication into addition,")
    print("   because multiplying powers adds their exponents. The price is that")
    print("   opening ends in g^m, and recovering m means counting powers of g.")
    print()

    print("7. WHERE COUNTING POWERS STOPS")
    m3, m4 = 6, 7
    wrapped = unmask(times(lock(m3, 2), lock(m4, 9)), SECRET_X)
    print(f"   Lock {m3} and {m4}, multiply, open: g^{m3 + m4} = {wrapped} = {G}^{count_powers(wrapped)}.")
    print(f"   The total {m3 + m4} came back as {count_powers(wrapped)}: exponents wrap at {Q}, "
          f"and {m3 + m4} mod {Q} = {(m3 + m4) % Q}.")
    assert count_powers(wrapped) == (m3 + m4) % Q
    print("   A real system keeps every total far below q, and still has to search")
    print("   for m, so this only works because vote totals are small numbers.")
    print()

    print("8. A REUSED NONCE LEAKS")
    s1, s2 = lock(2, 5), lock(3, 5)
    ratio = s2[1] * pow(s1[1], -1, P) % P
    print(f"   Lock 2 and 3 with the same nonce r = 5: {s1} and {s2}.")
    print(f"   The two a values are equal ({s1[0]}), which anyone can see. Then")
    print(f"   b2 / b1 = {s2[1]} * {s1[1]}^-1 mod {P} = {ratio} = {G}^{count_powers(ratio)}: "
          f"the difference, {count_powers(ratio)}, with no key at all.")
    assert s1[0] == s2[0] and count_powers(ratio) == 1
    print()

    print("9. THIS TOY HIDES NOTHING")
    tries = 0
    for x in range(Q):
        tries += 1
        if pow(G, x, P) == H:
            break
    print(f"   Find x from the public h = {H}: try x = 0, 1, 2, ... -> x = {x}, "
          f"after {tries} tries.")
    assert x == SECRET_X
    print(f"   With p = {P} there are only {Q} keys. The same search against a")
    print("   4096-bit p is the discrete-log problem, which no known method")
    print("   solves in practice.")
    print("   The arithmetic on this page is real; the secrecy is not.")


if __name__ == "__main__":
    main()
