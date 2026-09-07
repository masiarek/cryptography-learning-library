#!/usr/bin/env bash
# The same claims from the shell, with the openssl your machine already has.
#
# Every openssl invocation here is one that prints IDENTICALLY under LibreSSL
# (macOS /usr/bin/openssl) and OpenSSL 3 (Linux). That is not automatic: a bare
# `openssl dgst -sha256` prints a bare hex string on LibreSSL and
# `SHA2-256(stdin)= ...` on OpenSSL 3 -- same digest, different line. `-r` is
# the spelling both agree on. See CONTRIBUTING.md, "Two openssls".
#
# Run:  bash a_hash_is_not_encryption_sh.sh
set -eu

show() { printf '\n$ %s\n' "$1"; eval "$1"; }

echo "1. THE PUBLISHED TEST VECTOR, FROM THE COMMAND LINE"
show "printf 'abc' | openssl dgst -sha256 -r"
echo "   ba7816bf...20015ad is NIST's published SHA-256 of 'abc'."
echo "   Your machine, any machine, any implementation: the same 32 bytes."

echo
echo "2. ANY SIZE IN, ONE SIZE OUT"
show "printf '' | openssl dgst -sha256 -binary | wc -c | tr -d ' '"
show "head -c 1000000 /dev/zero | openssl dgst -sha256 -binary | wc -c | tr -d ' '"
echo "   Nothing, and a megabyte, both produce 32 bytes."

echo
echo "3. THE DIGEST SIZE IS THE ALGORITHM'S, NOT THE INPUT'S"
show "printf 'abc' | openssl dgst -md5 -r"
show "printf 'abc' | openssl dgst -sha1 -r"
show "printf 'abc' | openssl dgst -sha512 -r"
echo "   16, 20 and 64 bytes. Longer is not 'more encrypted' -- there is no key"
echo "   in any of them. It is how much room a collision has to hide in."

echo
echo "4. ONE BYTE CHANGED, NOTHING IN COMMON"
show "printf 'the quick brown fox' | openssl dgst -sha256 -r"
show "printf 'the quick brown foy' | openssl dgst -sha256 -r"

echo
echo "5. NOW LOOK AT WHAT ENCRYPTION'S COMMAND LINE NEEDS AND HASHING'S DOES NOT"
show "printf 'attack at dawn' | openssl enc -aes-256-cbc -K 00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff -iv 000102030405060708090a0b0c0d0e0f | xxd -p"
echo "   -K is a key and -iv is an initialisation vector. Take either away and"
echo "   the command refuses. Then run it backwards:"
show "printf 'attack at dawn' | openssl enc -aes-256-cbc -K 00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff -iv 000102030405060708090a0b0c0d0e0f | openssl enc -d -aes-256-cbc -K 00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff -iv 000102030405060708090a0b0c0d0e0f"
echo
echo "   That round trip is what a cipher IS: -d undoes it, given the key."
echo "   There is no -d for dgst. Not missing -- there is nothing for it to do."
