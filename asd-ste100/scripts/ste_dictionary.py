"""Look words up in a dictionary file that the user supplies, or else in a built-in word list.

Usage:
  python ste_dictionary.py lookup <word or "phrase">... [--issue N] [--dictionary PATH]
  python ste_dictionary.py check <text-file> [--issue N] [--dictionary PATH]

The default dictionary is ~/.asd-ste100/dictionary.jsonl. The format is described in
references/dictionary-file.md. If there is no dictionary, the script uses
references/microsoft-word-list.jsonl: plain-language suggestions, not ASD-STE100 vocabulary.

Exits 0 when it runs, also when there is no dictionary. Exits 1 if a file can't be read or
the dictionary has errors: a damaged dictionary is rejected, never partly used.
"""
import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_DICTIONARY = Path.home() / ".asd-ste100" / "dictionary.jsonl"
BUILT_IN_LIST = Path(__file__).resolve().parents[1] / "references" / "microsoft-word-list.jsonl"
KINDS = ("dictionary", "suggestions")
STATUSES = ("approved", "not_approved")

FENCED_CODE = re.compile(r"^ {0,3}(```+|~~~+).*?(?:^ {0,3}\1[`~]*[ \t]*$|\Z)", re.M | re.S)
INLINE_CODE = re.compile(r"`[^`\n]+`")
WORD = re.compile(r"(?:[^\W\d_]\.){2,}|[^\W\d_]+(?:['’-][^\W\d_]+)*")  # "e.g." or "word"
IDENTIFIER = re.compile(r"\S*[\d_/\\@]\S*")


class InputError(Exception):
    pass


def normalize(text):
    return " ".join(text.replace("’", "'").lower().split())


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as error:
        raise InputError(f"Can't read {path}: {error}")


def is_text(value):
    return isinstance(value, str) and bool(value.strip())


def is_text_list(value):
    return isinstance(value, list) and all(is_text(item) for item in value)


def is_suggestions(header):
    return header.get("kind") == "suggestions"


def entry_problems(entry, suggestions):
    if not isinstance(entry, dict):
        return ["not a JSON object"]
    problems = [f"'{field}' is missing or is not text"
                for field in (("word", "guidance") if suggestions else ("word", "pos"))
                if not is_text(entry.get(field))]
    if not suggestions:
        if entry.get("status") not in STATUSES:
            problems.append("'status' must be 'approved' or 'not_approved'")
        if entry.get("status") == "approved" and not is_text(entry.get("meaning")):
            problems.append("an approved word needs a 'meaning'")
    problems += [f"'{field}' must be a list of text" for field in ("alternatives", "forms")
                 if not is_text_list(entry.get(field, []))]
    return problems


def load_dictionary(path):
    """Return (header, index). The index maps each word and listed form to all its entries."""
    header, index, errors = None, {}, []
    for number, line in enumerate(read_text(path).split("\n"), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except ValueError as error:
            errors.append(f"line {number}: not valid JSON ({error})")
            continue
        if header is None:
            if not (isinstance(record, dict) and is_text(record.get("standard"))
                    and is_text(record.get("issue"))):
                raise InputError(f"{path}, line {number}: the first line must be a header with "
                                 "'standard' and 'issue' as text")
            if record.get("kind", "dictionary") not in KINDS:
                raise InputError(f"{path}, line {number}: 'kind' must be 'dictionary' or 'suggestions'")
            header = record
            continue
        problems = entry_problems(record, is_suggestions(header))
        if problems:
            errors.append(f"line {number}: " + "; ".join(problems))
            continue
        for key in {normalize(text) for text in [record["word"], *record.get("forms", [])]}:
            index.setdefault(key, []).append(record)
    if errors:
        raise InputError(f"{path} has errors and was not used:\n  " + "\n  ".join(errors))
    if header is None:
        raise InputError(f"{path} has no header line")
    if not index:
        raise InputError(f"{path} has no entries")
    return header, index


def describe_suggestion(entry):
    alternatives = f" Alternatives: {'; '.join(entry['alternatives'])}." if entry.get("alternatives") else ""
    page = f" [{entry['page']}]" if entry.get("page") else ""
    return f"{entry['word']}: {entry['guidance']}{alternatives}{page}"


def describe(entry):
    if entry["status"] == "approved":
        detail = f"approved. {entry['meaning']}"
    else:
        detail = "not approved. Alternatives: " + ("; ".join(entry.get("alternatives", [])) or "none given")
    page = f" [page {entry['page']}]" if entry.get("page") else ""
    return f"{entry['word']} ({entry['pos']}): {detail}{page}"


def print_source(header, required_issue):
    if is_suggestions(header):
        print(f"Source: {header['standard']}, {header['issue']}. These are plain-language suggestions, "
              "not ASD-STE100 vocabulary.")
        if required_issue:
            print(f"ASD-STE100 Issue {required_issue} was not checked.")
        return
    print(f"Source: {header['standard']} Issue {header['issue']} (dictionary file supplied by the user)")
    if required_issue and normalize(required_issue) != normalize(header["issue"]):
        print(f"WARNING: Issue {required_issue} is required, so these results are not authoritative.")


def lookup(index, words, suggestions):
    for word in words:
        key = normalize(word)
        entries = index.get(key) or index.get(key.rstrip("."), [])
        if not entries and suggestions:
            print(f"{word}: no suggestion.")
        elif not entries:
            print(f"{word}: not listed. Check if it is a technical name or technical verb, "
                  "or a form of a listed word.")
        for entry in entries:
            print(describe_suggestion(entry) if suggestions else describe(entry))


def find_words(text, index):
    """Map each word, and each listed phrase, in the prose to its line numbers."""
    found = {}

    def blank(match):
        # A listed term such as "and/or" looks like an identifier, so record it here.
        term = normalize(match.group().strip(".,;:!?()[]\"'“”‘’*"))
        if match.re is IDENTIFIER and term in index:
            found.setdefault(term, []).append(match.string.count("\n", 0, match.start()) + 1)
        # The null character is a break that phrases can't cross.
        return "\0" + re.sub(r"[^\n]", " ", match.group())[1:]

    for pattern in (FENCED_CODE, INLINE_CODE, IDENTIFIER):
        text = pattern.sub(blank, text)
    tokens = [(normalize(m.group()), m.start(), m.end()) for m in WORD.finditer(text)]
    longest = max(len(key.split()) for key in index)
    for i, (word, start, end) in enumerate(tokens):
        line = text.count("\n", 0, start) + 1
        found.setdefault(word, []).append(line)
        phrase = word
        for j in range(i + 1, min(i + longest, len(tokens))):
            if text[end:tokens[j][1]].strip():
                break
            phrase, end = f"{phrase} {tokens[j][0]}", tokens[j][2]
            if phrase in index:
                found.setdefault(phrase, []).append(line)
    return found


def word_label(word, lines):
    lines = sorted(set(lines))
    return f"{word} (line{'s' if len(lines) > 1 else ''} {', '.join(map(str, lines))})"


def check_suggestions(index, text):
    found = [(word, lines) for word, lines in sorted(find_words(text, index).items()) if word in index]
    if found:
        print("\nSuggestions (use one only if its guidance fits the meaning in the text):")
    else:
        print("\nNo suggestions.")
    for word, lines in found:
        print(f"- {word_label(word, lines)}")
        for entry in index[word]:
            print(f"    {describe_suggestion(entry)}")
    print("\nThis checks words only. It does not show compliance with ASD-STE100.")


def check(index, text):
    groups = {"unapproved": [], "depends": [], "approved": [], "unlisted": []}
    for word, lines in sorted(find_words(text, index).items()):
        label = word_label(word, lines)
        statuses = {entry["status"] for entry in index.get(word, [])}
        group = ("unlisted" if not statuses else "depends" if len(statuses) > 1
                 else "approved" if "approved" in statuses else "unapproved")
        groups[group].append((word, label))

    for group, title in (("unapproved", "Not approved"),
                         ("depends", "Depends on part of speech or meaning")):
        if groups[group]:
            print(f"\n{title}:")
            for word, label in groups[group]:
                print(f"- {label}")
                for entry in index[word]:
                    print(f"    {describe(entry)}")
    if groups["unlisted"]:
        print("\nNot listed (check for technical names, technical verbs and forms of listed words):")
        for _, label in groups["unlisted"]:
            print(f"- {label}")
    print(f"\nListed as approved: {len(groups['approved'])}. "
          "Their part of speech and meaning in the text were not checked.")
    print("This checks words only. It does not show compliance with the standard.")


def main():
    parser = argparse.ArgumentParser(description="Look words up in a dictionary file that you supply, or else in a built-in word list.")
    commands = parser.add_subparsers(dest="command", metavar="command")
    commands.required = True
    lookup_parser = commands.add_parser("lookup", help="show every entry for one or more words")
    lookup_parser.add_argument("words", nargs="+", metavar="word")
    check_parser = commands.add_parser("check", help="list the words in a text file that need attention")
    check_parser.add_argument("file")
    for command in (lookup_parser, check_parser):
        command.add_argument("--issue", help="the issue of the standard that the document requires")
        command.add_argument("--dictionary", type=Path, help=f"default: {DEFAULT_DICTIONARY}")
    args = parser.parse_args()

    path = args.dictionary or DEFAULT_DICTIONARY
    if not path.exists():
        print(f"No dictionary file at {path}. It is optional: using the built-in word list.")
        path = BUILT_IN_LIST
    try:
        header, index = load_dictionary(path)
        text = read_text(args.file) if args.command == "check" else None
    except InputError as error:
        print(error, file=sys.stderr)
        return 1
    print_source(header, args.issue)
    if args.command == "lookup":
        lookup(index, args.words, is_suggestions(header))
    elif is_suggestions(header):
        check_suggestions(index, text)
    else:
        check(index, text)
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    sys.exit(main())
