# ip-purity-checker

A tiny, dependency-free CLI that checks whether IP addresses look like
clean residential exits, proxy-flagged addresses, or hosting/datacenter
ranges. Handy when you maintain a list of proxy or VPN nodes and want a
quick purity pass before trusting an exit.

Data comes from the public [ip-api.com](https://ip-api.com) batch
endpoint (no API key needed for non-commercial use — respect its rate
limits). Verdicts are based on the provider's `proxy`, `hosting`, and
`mobile` flags; they describe the address, not a live traffic test
through the node.

## Usage

```bash
python3 ip_purity.py 8.8.8.8 1.1.1.1
python3 ip_purity.py --json 8.8.8.8
cat ips.txt | python3 ip_purity.py -
```

Example output:

```
        8.8.8.8  hosting       Ashburn, United States  Google LLC  AS15169 Google LLC
```

Verdicts: `clean`, `proxy-flagged`, `hosting`, `mobile`, `unknown`.

## Tests

```bash
python3 -m unittest discover -s tests
```

## License

MIT
