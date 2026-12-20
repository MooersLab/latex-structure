#!/usr/bin/env python3
"""Check the links in Markdown and Org files.

Usage: python3 tools/check-links.py FILE...

Three kinds of link are checked.

* A relative link or image, such as ``[guide](docs/guide.md)``, must
  name a file that exists.
* An anchor, such as ``[keys](#key-bindings)``, must match a heading of
  the target Markdown file.
* A web link must answer.  A 404 or 410 answer or an unknown host is an
  error.  Any other failure, such as a timeout or a 403 from a site
  that refuses scripts, is reported as unverified and is not an error.

Pass ``--offline`` to skip the web links.  The exit status is 1 when a
link is broken.  Only the Python standard library is used.
"""

import os
import re
import socket
import sys
import urllib.error
import urllib.request

MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
ORG_LINK = re.compile(r"\[\[([^\]]+)\](?:\[[^\]]*\])?\]")
BARE_URL = re.compile(r"https?://[^\s<>\"'`)\]}]+")
CODE_FENCE = re.compile(r"^\s*(```|#\+begin_src|#\+end_src|#\+begin_example|#\+end_example)", re.I)
GONE = {404, 410}
TIMEOUT_SECONDS = 20


def read_lines_outside_code(path):
    """Yield (line number, line) for the lines of PATH outside code blocks."""
    in_code = False
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, start=1):
            if CODE_FENCE.match(line):
                in_code = not in_code
                continue
            if not in_code:
                yield number, line


def collect_links(path):
    """Return a list of (line number, target) for every link in PATH."""
    link_pattern = ORG_LINK if path.endswith(".org") else MARKDOWN_LINK
    links = []
    for number, line in read_lines_outside_code(path):
        targets = [match.group(1) for match in link_pattern.finditer(line)]
        # Inline code may hold link-like text that is not a link.
        prose = re.sub(r"`[^`]*`|~[^~]*~|=[^=]*=", "", line)
        targets += [url.rstrip(".,;:") for url in BARE_URL.findall(prose)]
        for target in dict.fromkeys(targets):
            links.append((number, target))
    return links


def heading_anchors(path):
    """Return the set of GitHub-style anchors for the headings of PATH."""
    anchors = set()
    for _number, line in read_lines_outside_code(path):
        match = re.match(r"#{1,6}\s+(.*?)\s*#*\s*$", line)
        if match:
            text = re.sub(r"`|\*|\[([^\]]*)\]\([^)]*\)", r"\1", match.group(1))
            slug = re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")
            anchors.add(slug)
    return anchors


def check_local(path, target):
    """Return an error string for the local link TARGET in PATH, or None."""
    if target.startswith("*"):  # An Org link to a headline of the same file.
        return None
    target = re.sub(r"^file:", "", target)
    file_part, _, anchor = target.partition("#")
    file_part = file_part.split("::")[0]
    linked = os.path.normpath(os.path.join(os.path.dirname(path), file_part)) if file_part else path
    if not os.path.exists(linked):
        return "missing file %s" % linked
    if anchor and linked.endswith(".md") and anchor.lower() not in heading_anchors(linked):
        return "no heading for #%s in %s" % (anchor, linked)
    return None


def check_web(url):
    """Return (status, detail) for URL: status is ok, broken, or unverified."""
    request = urllib.request.Request(url, headers={"User-Agent": "latex-structure-link-check"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return "ok", str(response.status)
    except urllib.error.HTTPError as error:
        return ("broken" if error.code in GONE else "unverified"), "HTTP %d" % error.code
    except urllib.error.URLError as error:
        unknown_host = isinstance(error.reason, socket.gaierror)
        return ("broken" if unknown_host else "unverified"), str(error.reason)
    except (socket.timeout, OSError) as error:
        return "unverified", str(error)


def main(arguments):
    offline = "--offline" in arguments
    paths = [argument for argument in arguments if not argument.startswith("--")]
    if not paths:
        print(__doc__)
        return 2
    broken = unverified = checked = 0
    web_results = {}
    for path in paths:
        for number, target in collect_links(path):
            where = "%s:%d" % (path, number)
            if target.startswith(("mailto:", "info:", "help:", "elisp:")):
                continue
            checked += 1
            if not target.startswith(("http://", "https://")):
                error = check_local(path, target)
                if error:
                    broken += 1
                    print("BROKEN      %s  %s (%s)" % (where, target, error))
                continue
            if offline:
                continue
            if target not in web_results:
                web_results[target] = check_web(target)
            status, detail = web_results[target]
            if status == "broken":
                broken += 1
                print("BROKEN      %s  %s (%s)" % (where, target, detail))
            elif status == "unverified":
                unverified += 1
                print("UNVERIFIED  %s  %s (%s)" % (where, target, detail))
    print("%d links checked, %d broken, %d unverified" % (checked, broken, unverified))
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
