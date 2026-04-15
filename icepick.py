import requests
import argparse
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse, urljoin

def enumerate(url):
    if not urlparse(url).scheme:    # splits a URL into parts (scheme i.e. protocol, netloc, path, etc.).
        return "http://" + url      # In the case the user wrote only a domain without http:// or https:// then add it. If the website uses SSL, this will redirect to HTTPS automatically.
    return url

def parse_status_codes(rawCodes):
    statusCodes = set()
    for item in rawCodes.split(","):
        item = item.strip()
        if not item:
            continue
        try:
            statusCodes.add(int(item))
        except ValueError:
            print(f"[-] Invalid status code '{item}'. Use a comma-separated list like 200,301,302")
            sys.exit(1)

    if not statusCodes:
        print("[-] No valid status codes were provided.")
        sys.exit(1)

    return statusCodes


def looks_like_directory(candidate, finalUrl, redirectLocation):
    if candidate.endswith("/"):
        return True

    tail = candidate.rstrip("/").split("/")[-1]
    if "." in tail:
        return False

    if finalUrl and finalUrl.endswith("/"):
        return True

    if redirectLocation and redirectLocation.endswith("/"):
        return True

    return True


def fetch_url(url, timeout):
    try:
        response = requests.get(url, timeout=timeout, allow_redirects=True)
        return {
            "ok": True,
            "status": response.status_code,
            "finalUrl": response.url,
            "redirectLocation": response.headers.get("Location", ""),
        }
    except requests.exceptions.Timeout:
        return {"ok": False, "error": "timeout"}
    except requests.exceptions.RequestException:
        return {"ok": False, "error": "connection"}


def brute(baseUrl, wordlist, statusCodes, threads, timeout, recursiveDepth, quiet):
    baseUrl = enumerate(baseUrl)  # Normalize URL before bruteforcing
    if not baseUrl.endswith('/'):  # Make sure the URL ends with a slash (/) to append words safely
        baseUrl += '/'

    cleanedWords = [word.strip() for word in wordlist if word.strip()]
    currentPrefixes = {""} # Prefixes are used when enumerating subdirectories, if a directory is found.
    visitedPrefixes = {""} # Used to coordinate between threads.

    for depth in range(recursiveDepth + 1):
        nextPrefixes = set()
        futures = {}

        with ThreadPoolExecutor(max_workers=threads) as executor: # For each dept create a thread pool
            for prefix in currentPrefixes: # For each prefix, i.e. for each directory found
                for word in cleanedWords:  # Search subdirectories
                    path = f"{prefix}{word}"
                    url = urljoin(baseUrl, path)
                    futures[executor.submit(fetch_url, url, timeout)] = (url, path, word)

            for future in as_completed(futures):
                url, path, word = futures[future]
                result = future.result()

                if not result["ok"]:
                    if result["error"] == "timeout":
                        if not quiet:
                            print(f"[-] Timeout with {url}")
                    else:
                        if not quiet:
                            print(f"[-] Failed Connection {url}")
                    continue

                status = result["status"]
                finalUrl = result["finalUrl"]
                redirectLocation = result["redirectLocation"]

                if status in statusCodes:
                    print(f"[+] Found {url}, HTTP {status}")
                    if depth < recursiveDepth and looks_like_directory(word, finalUrl, redirectLocation): # Try to enumerate subdirectories
                        directoryPrefix = path.rstrip("/") + "/"
                        if directoryPrefix not in visitedPrefixes:
                            nextPrefixes.add(directoryPrefix)
                else:
                    if not quiet:
                        print(f"[-] Not found {url}, HTTP {status}")

        if depth < recursiveDepth:
            currentPrefixes = nextPrefixes - visitedPrefixes
            visitedPrefixes.update(currentPrefixes)
            if not currentPrefixes:
                break

if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument("baseUrl", metavar="base_url", help="Base URL from where to start enumerating")
    parser.add_argument("wordlist", nargs="?", default="wordlist.txt", help="Path to wordlist file (default: wordlist.txt; use '-' or '--stdin' for stdin)")
    parser.add_argument("-t", "--threads", type=int, default=10, help="Number of worker threads (default: 10)")
    parser.add_argument("-r", "--recursive-depth", dest="recursiveDepth", type=int, default=0, help="How many subdirectory levels to recurse into (default: 0)")
    parser.add_argument("--timeout", type=float, default=1.0, help="Request timeout in seconds (default: 1.0)")
    parser.add_argument("--status-codes", dest="statusCodes", default="200,301,302", help="Comma-separated status codes considered valid (default: 200,301,302)")
    parser.add_argument("--stdin", action="store_true", help="Read wordlist from stdin")
    parser.add_argument("-q", "--quiet", action="store_true", help="Only print successful hits")
    args = parser.parse_args()

    if args.threads < 1:
        print("[-] --threads must be at least 1")
        sys.exit(1)

    if args.recursiveDepth < 0:
        print("[-] --recursive-depth cannot be negative")
        sys.exit(1)

    if args.timeout <= 0:
        print("[-] --timeout must be greater than 0")
        sys.exit(1)

    statusCodes = parse_status_codes(args.statusCodes)

    if args.stdin or args.wordlist in ("-", "--stdin"):
        wordlist = [line for line in sys.stdin]
    else:
        try:
            with open(args.wordlist, "r", encoding="utf-8", errors="ignore") as f:
                wordlist = [line for line in f]
        except OSError as e:
            print(f"[-] Could not open wordlist file '{args.wordlist}': {e}")
            sys.exit(1)

    brute(args.baseUrl, wordlist, statusCodes, args.threads, args.timeout, args.recursiveDepth, args.quiet)