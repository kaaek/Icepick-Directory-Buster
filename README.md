# Icepick Directory Buster

Named after Intrusion Countermeasures Electronics (ICE), a layer of net security in the Cyberpunk 2077 universe, Icepick breaks layers of security through sheer force. Icepick is a directory busting tool that leverages threading to provide fast enumeration. It can read wordlists from a file or standard input.

**Setup:** Icepick requires the `requests` Python library. To install it, run: `python -m pip install requests`

**Usage:** `python .\icepick.py [-h] [-t THREADS] [-r RECURSIVEDEPTH] [--timeout TIMEOUT] [--status-codes STATUSCODES] [--stdin] [-q] baseUrl [wordlist]`

**Args:**
- `baseUrl` (str): Base URL from where to start enumerating
- `wordlist` (str): Path to wordlist file (default: wordlist.txt; use '-' or '--stdin' for stdin)

**Options:**
- `-h, --help` show a help message and exit
- `-t, --threads` (int): Number of worker threads (default: 10)
- `-r, --recursive-depth` (int): How many subdirectory levels to recurse into (default: 0)
- `--timeout` (int): Request timeout in seconds (default: 1.0)
- `--status-codes` (list): Comma-separated status codes considered valid (default: 200,301,302)
- `--stdin` Read wordlist from stdin
- `-q, --quiet` Only print successful hits

**Example:**
```PowerShell
python .\icepick.py .\small.txt # defaults to example.com
python .\icepick.py megacorpone.com .\small.txt
python .\icepick.py megacorpone.com .\small.txt -q
python .\icepick.py megacorpone.com .\small.txt -t 30 -r 2 --status-codes 200,301,302,403
type .\small.txt | python .\icepick.py megacorpone.com --stdin
```

# References
- CrackAllCode Directory Buster - [repository](https://github.com/crackallcode/Directory-Buster/tree/main)
- Toothless5143 Directory Buster - [repository](https://github.com/Toothless5143/Dir-Buster/blob/main/dir_buster.py)
