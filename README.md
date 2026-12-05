# TCS HackQuest 11 — Round 1

Write-ups for the Round 1 CTF challenges solved during TCS HackQuest Season 11.

**Contest Date:** 5th December 2026
**Challenges Solved:** Identity Leak, Click Bait, Spin Your Luck

## Repository Structure

```
round 1
├── 1-identity leak
│   ├── files
│   │   └── given files
│   └── screenshots
│       └── output
├── 2-click bait
│   ├── files
│   │   └── given files
│   └── screenshots
│       └── output
├── 3-spin your luck
│   ├── output
│   └── screenshots
└── report
```

Each challenge folder contains the files provided for that challenge (where applicable, under `files/given files`), process/evidence screenshots (under `screenshots`), any decoded/derived output files (under `output`), and its write-up below documents the approach taken. The `report` folder holds the official submitted report.

---

## 1. Identity Leak

**Flag:** `HQ11{519f2daf78c6bbf916b64931edf7a9d3}`

**Category:** Cryptography / Certificate Analysis

### Files Given
- `key_a68B3D948c.pem`
- `cert_a68B3D948c.pem`

### Approach

1. **Identify the files** — Running OpenSSL on the provided `.pem` files showed the key algorithm was elliptic curve (EC/ECDSA), P-256 curve, not RSA.
2. **Inspect the certificate**
   ```bash
   openssl x509 -in cert_a68B3D948c.pem -text -noout
   ```
   This printed the standard X.509 fields — subject, issuer, validity, public key — and, importantly, the X509v3 extensions section.
3. **Spot the hidden data** — Inside the extensions was a **Netscape Comment** field containing a base64-encoded string, unusual data to find in a certificate. This matched the challenge's hint to "investigate the document and uncover what was not meant to be seen."
4. **Decode it**
   ```bash
   echo "SFExMXs1MTlmMmRhZjc4YzZiYmY5MTZiNjQ5MzFlZGY3YTlkM30=" | base64 -d
   ```
   This revealed the flag directly.

---

## 2. Click Bait

**Flag:** `HQ11{cf6429be1b1c703ad19404a65c821456}`

**Category:** Social Engineering / Malware Analysis

### Overview
A fake Cloudflare "verification" page used the ClickFix technique, instructing the user to press Win+R, Ctrl+V, and Enter — tricking them into pasting and running a malicious PowerShell command from the clipboard instead of downloading a file.

### Approach

1. **Identify the lure** — The page simulated a Cloudflare CAPTCHA/verification flow and prompted the classic ClickFix sequence (Win+R → Ctrl+V → Enter).
2. **Inspect the page source** — Using DevTools, found that a PowerShell command was silently copied to the clipboard via JavaScript, using `iex` (Invoke-Expression) to execute a script.
3. **Analyze the PowerShell script** — The script displayed a fake "installing root certificates" progress bar as a decoy while, in the background, it:
   - Held an encrypted payload in a variable (`encData`, base64-encoded)
   - Had a key embedded directly in the script (`key1`, base64-encoded)
   - Fetched a second key hidden in a CSS comment on a remote `style.css` file (`key2`, base64-encoded)
4. **Reconstruct the key** — `key1` and `key2`, once base64-decoded, were concatenated as plain text to form the final key: `d656289d`.
5. **Decrypt the payload**
   ```python
   import base64

   enc_data = (
       "M0RcQlcVaRYLUUdTQUsZSSVVQV9EUU0dRBRmT0FMXAlEYFBEW15QBwVCXFlcGhlJ"
       "N0JUQkdLGUZVBgUTEntWCRRaUEJXGhlJNFNHVVdWTScLW0VaV0xcRFUGBTxhTFgW"
       "EBtmWlddSURJZVBVXVZdF0QEPzwRGG8BFl9TX1FZTQ0LWBVVXVVJCAFCUBgSYVYR"
       "FhZTWlNfA25ufmQHA0NaAlICBw9QXQgGVVUCBgFZXVVdAgUCUw4MB1wEBAIHDkRu"
   )

   key = b"d656289d"
   ciphertext = base64.b64decode(enc_data)
   plaintext = bytes(byte ^ key[i % len(key)] for i, byte in enumerate(ciphertext))
   print(plaintext.decode("ascii"))
   ```
6. **Flag retrieved** — Output: `HQ11{cf6429be1b1c703ad19404a65c821456}`

---

## 3. Spin Your Luck

**Flag:** `HQ11{e655c7247d9f796b201bfbc5850e2120}`

**Category:** Client-Side Logic / Browser Exploitation

### Overview
A "lucky spin wheel" game claimed unlimited spins at a Grand Jackpot prize, but the jackpot could never be won by chance.

### Approach

1. **Observe the game behavior** — The wheel consistently missed the Grand Jackpot segment despite unlimited spins.
2. **Check for server involvement** — Using Burp Suite, confirmed no HTTP requests/responses occurred during a spin, meaning the outcome logic was entirely client-side in JavaScript with no backend validation.
3. **Inspect the source in DevTools** — Found `wheel.js`, containing:
   - `WHEEL_SEGMENTS`: an array of prizes, each with a `weight` value, where `GRAND_JACKPOT` has `isJackpot: true`
   - `WHEEL_CONFIG`: with `jackpotEnabled: false` and `nearMissProbability: 0.5`
   - `selectSpinOutcome()`: the function deciding the result, which excludes the jackpot segment from the selection pool entirely while `jackpotEnabled` is `false`
4. **Patch the config at runtime** — Via the DevTools Console:
   ```js
   WHEEL_CONFIG.jackpotEnabled = true;
   WHEEL_CONFIG.nearMissProbability = 0;
   ```
   This added the jackpot segment back into the weighted selection pool and disabled the scripted near-miss outcome.
5. **Force the outcome deterministically** — Since `selectSpinOutcome()` relies on `Math.random()` for both the near-miss roll and the final segment roll, overrode it in console to control the result:
   ```js
   Math.random = () => 0.99;
   ```
   With `roll` fixed at `0.99`, `cursor = roll * totalWeight` lands at the high end of the weighted range, which falls on the Grand Jackpot segment at the end of the pool in the weighted selection loop.
6. **Trigger the win and capture the flag** — Spinning the wheel landed squarely on the Grand Jackpot segment, revealing the win dialog with the flag.

---

## Tools Used
- OpenSSL
- Python 3 (pycryptodome, base64)
- Burp Suite
- Browser DevTools (Sources, Console, Network/Debugger panels)
- CyberChef (for cross-checking encodings)

## Disclaimer
These write-ups document challenges solved individually as part of TCS HackQuest Season 11, Round 1, for educational and portfolio purposes.
