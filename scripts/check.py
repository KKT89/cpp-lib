#!/usr/bin/env python3
"""Check the conventions in AGENTS.md that a machine can decide.

  layout   every library is include/<category>/<name>.hpp + docsrc/library/<category>/<name>.md (snake_case)
  hpp      '#pragma once' first, no bits/stdc++.h, no 'using namespace std',
           local includes relative to include/, standard headers included for the std:: names in use
  md       title and summary first, no hand-written generated sections, 'parent:' points to a header
           that the sub-library includes, Interface comments aligned at (longest code + 3 spaces)
  format   headers match .clang-format
  compile  every header compiles as the only include (C++20)
  link     all headers together in two translation units (name clashes, definitions that are not inline)
  docs     scripts/docs.py build (Zensical, strict)

Stale and unregistered verify files are listed at the end. They do not fail the check.
Environment: CXX selects the compiler (default: g++).
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from _internal.docs_common import read_meta
from _internal.project_paths import DOCSRC_LIBRARY, INCLUDE_ROOT, ROOT
from _internal.verify_data import load_status, report_verify_status

CXX = [os.environ.get("CXX", "g++"), "-std=c++20", "-I", "include"]

NAME_RE = re.compile(r"[a-z0-9_]+/[a-z0-9_]+")
LOCAL_INCLUDE_RE = re.compile(r'^\s*#\s*include\s*"([^"]+)"')
SYSTEM_INCLUDE_RE = re.compile(r"^\s*#\s*include\s*<([^>]+)>")
STD_NAME_RE = re.compile(r"\bstd::(\w+)|\b(assert)\s*\(")
GENERATED_HEADINGS = ("## Code", "## Bundled", "## Verify", "## Sub Libraries", "## Parent Library")
ANSI_COLOR_RE = re.compile(r"\x1b\[[0-9;]*m")
TRACEBACK = "Traceback (most recent call last):"

# Standard headers that provide each std:: name (and assert). Including any one of them is enough.
# The list covers the names that are easy to get through another header by accident; other names are not checked.
STD_HEADERS: dict[str, set[str]] = {}
for _line in """
algorithm: adjacent_find all_of any_of binary_search clamp copy copy_if copy_n count count_if equal equal_range
algorithm: fill fill_n find find_if find_if_not for_each generate includes inplace_merge is_sorted
algorithm: lexicographical_compare lower_bound make_heap max max_element merge min min_element minmax
algorithm: minmax_element mismatch move next_permutation none_of nth_element partial_sort partition
algorithm: partition_point pop_heap prev_permutation push_heap remove remove_if replace reverse rotate
algorithm: search set_difference set_intersection set_union shuffle sort sort_heap stable_partition
algorithm: stable_sort swap_ranges transform unique upper_bound
array: array get to_array
bit: bit_cast bit_ceil bit_floor bit_width countl_one countl_zero countr_one countr_zero endian
bit: has_single_bit popcount rotl rotr
bitset: bitset
cassert: assert
cctype: isalnum isalpha isdigit islower isspace isupper tolower toupper
chrono: chrono
cinttypes: int8_t int16_t int32_t int64_t intmax_t uint8_t uint16_t uint32_t uint64_t uintmax_t
cmath: abs acos asin atan atan2 cbrt ceil copysign cos exp fabs floor fmod hypot isfinite isinf isnan lerp
cmath: llround log log10 log2 lround pow round sin sqrt tan trunc
compare: compare_three_way partial_ordering strong_ordering three_way_comparable weak_ordering
complex: abs complex conj polar
concepts: convertible_to copyable default_initializable derived_from equality_comparable floating_point
concepts: integral invocable movable predicate regular regular_invocable same_as semiregular
concepts: signed_integral totally_ordered unsigned_integral
cstddef: byte nullptr_t ptrdiff_t size_t
cstdint: int8_t int16_t int32_t int64_t intmax_t intptr_t uint8_t uint16_t uint32_t uint64_t uintmax_t uintptr_t
cstdio: fflush fgets fputs fread fwrite getchar printf putchar puts remove scanf size_t snprintf sscanf
cstdlib: abort abs atoi atoll exit free labs llabs malloc qsort rand size_t srand strtol strtoll strtoull
cstring: memcmp memcpy memmove memset size_t strcmp strlen
ctime: clock clock_t size_t time time_t
deque: deque
format: format
fstream: ifstream ofstream
functional: bind bind_front bit_and bit_or bit_xor cref divides equal_to function greater greater_equal
functional: identity invoke less less_equal logical_and logical_not logical_or mem_fn minus modulus
functional: multiplies negate not_equal_to not_fn plus ref reference_wrapper
iomanip: setfill setprecision setw
ios: fixed ios ios_base
iostream: cerr cin clog cout endl fixed flush ios ios_base istream ostream ws
istream: fixed ios ios_base istream ws
iterator: advance back_inserter distance front_inserter inserter istream_iterator iterator_traits
iterator: make_reverse_iterator next ostream_iterator prev reverse_iterator
limits: numeric_limits
list: list
map: map multimap
memory: allocator make_shared make_unique shared_ptr unique_ptr
numbers: numbers
numeric: accumulate adjacent_difference exclusive_scan gcd inclusive_scan inner_product iota lcm midpoint
numeric: partial_sum reduce
optional: make_optional nullopt optional
ostream: endl fixed flush ios ios_base ostream
queue: priority_queue queue
random: bernoulli_distribution default_random_engine mt19937 mt19937_64 normal_distribution random_device
random: uniform_int_distribution uniform_real_distribution
ranges: views
set: multiset set
span: dynamic_extent span
sstream: istringstream ostringstream stringstream
stack: stack
stdexcept: domain_error invalid_argument logic_error out_of_range overflow_error runtime_error
string: basic_string char_traits getline stod stoi stol stold stoll stoul stoull string to_string
string_view: string_view
tuple: apply forward_as_tuple get make_tuple tie tuple tuple_cat
type_traits: common_type common_type_t conditional conditional_t conjunction decay decay_t disjunction
type_traits: enable_if enable_if_t false_type integral_constant invoke_result invoke_result_t
type_traits: is_arithmetic is_arithmetic_v is_constant_evaluated is_convertible is_convertible_v
type_traits: is_floating_point is_floating_point_v is_integral is_integral_v is_same is_same_v is_signed
type_traits: is_signed_v is_unsigned is_unsigned_v make_signed make_signed_t make_unsigned
type_traits: make_unsigned_t remove_cvref remove_cvref_t remove_reference remove_reference_t true_type void_t
unordered_map: unordered_map unordered_multimap
unordered_set: unordered_multiset unordered_set
utility: as_const cmp_equal cmp_greater cmp_less declval exchange forward get in_range index_sequence
utility: index_sequence_for integer_sequence make_index_sequence make_pair move pair swap
variant: get get_if holds_alternative monostate variant visit
vector: vector
""".strip().splitlines():
    _header, _names = _line.split(": ")
    for _name in _names.split():
        STD_HEADERS.setdefault(_name, set()).add(_header)


def _run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, **kwargs)


def _clip(output: str, limit: int = 12) -> str:
    lines = output.rstrip().splitlines()
    if len(lines) > limit:
        lines[limit:] = [f"... ({len(lines) - limit} more lines)"]
    return "\n".join(lines)


def _library_names(root: Path, suffix: str) -> set[str]:
    return {path.relative_to(root).with_suffix("").as_posix() for path in root.rglob(f"*{suffix}")}


def check_layout(hpps: set[str], mds: set[str]) -> list[str]:
    errors: list[str] = []
    for name in sorted(hpps | mds):
        if not NAME_RE.fullmatch(name):
            errors.append(f"{name}: the path must be <category>/<name> in snake_case")
        if name not in mds:
            errors.append(f"include/{name}.hpp: docsrc/library/{name}.md is missing")
        if name not in hpps:
            errors.append(f"docsrc/library/{name}.md: include/{name}.hpp is missing")
    return errors


def check_header(name: str) -> list[str]:
    rel = f"include/{name}.hpp"
    lines = (ROOT / rel).read_text(encoding="utf-8").splitlines()
    errors: list[str] = []
    if not lines or lines[0] != "#pragma once":
        errors.append(f"{rel}:1: the first line must be '#pragma once'")

    included: set[str] = set()
    used: dict[str, int] = {}
    for lineno, line in enumerate(lines, 1):
        code = line.split("//", 1)[0]
        if "bits/stdc++.h" in code:
            errors.append(f"{rel}:{lineno}: do not include bits/stdc++.h")
        if re.search(r"\busing\s+namespace\s+std\b", code):
            errors.append(f"{rel}:{lineno}: do not write 'using namespace std'")
        if match := LOCAL_INCLUDE_RE.match(code):
            if not (INCLUDE_ROOT / match.group(1)).is_file():
                errors.append(f'{rel}:{lineno}: "{match.group(1)}" must be a path relative to include/')
        if match := SYSTEM_INCLUDE_RE.match(code):
            included.add(match.group(1))
        for std_name, assert_name in STD_NAME_RE.findall(code):
            used.setdefault(std_name or assert_name, lineno)

    for symbol, lineno in used.items():
        headers = STD_HEADERS.get(symbol)
        if headers and not headers & included:
            prefix = "" if symbol == "assert" else "std::"
            needed = " or ".join(f"<{header}>" for header in sorted(headers))
            errors.append(f"{rel}:{lineno}: {prefix}{symbol} needs #include {needed}")
    return errors


def _check_interface_block(rel: str, block: list[tuple[int, str]]) -> list[str]:
    rows = [(lineno, line, line.split("//", 1)[0].rstrip()) for lineno, line in block]
    column = max((len(code) for _, _, code in rows), default=0) + 3
    return [
        f"{rel}:{lineno}: the comment must start at column {column + 1} (longest code + 3 spaces)"
        for lineno, line, code in rows
        if code and "//" in line and line.index("//") != column
    ]


def check_doc(name: str) -> list[str]:
    rel = f"docsrc/library/{name}.md"
    lines = (ROOT / rel).read_text(encoding="utf-8").splitlines()
    errors: list[str] = []

    parent = read_meta(ROOT / rel).get("parent")
    if parent is not None:
        if not (INCLUDE_ROOT / parent).is_file():
            errors.append(f"{rel}: parent '{parent}' must be a header path relative to include/")
        elif f'#include "{parent}"' not in (INCLUDE_ROOT / f"{name}.hpp").read_text(encoding="utf-8"):
            errors.append(f'include/{name}.hpp: a sub-library must include its parent "{parent}"')

    start = lines.index("---", 1) + 1 if lines and lines[0] == "---" and "---" in lines[1:] else 0
    while start < len(lines) and not lines[start]:
        start += 1
    head = lines[start : start + 3]
    if len(head) < 3 or not head[0].startswith("# ") or head[1] or not head[2] or head[2].startswith("#"):
        errors.append(f"{rel}:{start + 1}: start with '# Title', an empty line, then the summary")

    section = ""
    block: list[tuple[int, str]] | None = None
    for lineno, line in enumerate(lines, 1):
        if "\t" in line:
            errors.append(f"{rel}:{lineno}: do not use tab characters")
        if line.startswith("```"):
            if block is not None and section == "## Interface":
                errors.extend(_check_interface_block(rel, block))
            block = [] if block is None else None
        elif block is not None:
            block.append((lineno, line))
        elif line.startswith("## "):
            section = line.rstrip()
            if section in GENERATED_HEADINGS:
                errors.append(f"{rel}:{lineno}: '{section}' is generated by scripts/docs.py; remove it")
    return errors


def check_format(name: str) -> list[str]:
    rel = f"include/{name}.hpp"
    result = _run(["clang-format", rel])
    if result.returncode != 0:
        return [f"{rel}: clang-format failed:\n{_clip(result.stderr)}"]
    if result.stdout != (ROOT / rel).read_text(encoding="utf-8"):
        return [f"{rel}: not formatted; run 'clang-format -i {rel}'"]
    return []


def check_compile(name: str) -> list[str]:
    result = _run([*CXX, "-fsyntax-only", "-x", "c++", "-"], input=f'#include "{name}.hpp"\n')
    if result.returncode != 0:
        return [f"include/{name}.hpp: does not compile as the only include:\n{_clip(result.stderr)}"]
    return []


def check_link(names: list[str]) -> list[str]:
    includes = "".join(f'#include "{name}.hpp"\n' for name in names)
    with tempfile.TemporaryDirectory() as tmp:
        sources = [Path(tmp, "a.cpp"), Path(tmp, "b.cpp")]
        sources[0].write_text(includes + "int main() {}\n", encoding="utf-8")
        sources[1].write_text(includes, encoding="utf-8")
        result = _run([*CXX, *map(str, sources), "-o", str(Path(tmp, "a.out"))])
    if result.returncode != 0:
        return [f"including every header from two translation units fails:\n{_clip(result.stderr)}"]
    return []


def check_docs_build() -> list[str]:
    result = _run([sys.executable, "scripts/docs.py", "build"])
    if result.returncode != 0:
        # Zensical colors its diagnostics even in a pipe, and a strict build ends with the traceback of the abort.
        log = [line for line in ANSI_COLOR_RE.sub("", result.stdout + result.stderr).splitlines() if line.strip()]
        if TRACEBACK in log:
            del log[log.index(TRACEBACK) : -1]  # the last line names the exception
        return ["docs build failed:\n" + "\n".join(line for line in log if not line.startswith("[verify]"))]
    return []


def main() -> int:
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    for tool in (CXX[0], "clang-format"):
        if shutil.which(tool) is None:
            print(f"{tool} is not installed", file=sys.stderr)
            return 1

    hpps = _library_names(INCLUDE_ROOT, ".hpp")
    mds = _library_names(DOCSRC_LIBRARY, ".md") - {"index"}
    names = sorted(hpps & mds)

    def each(check) -> list[str]:
        return [error for errors in pool.map(check, names) for error in errors]

    with ThreadPoolExecutor() as pool:
        link = pool.submit(check_link, names)
        docs = pool.submit(check_docs_build)
        compile_errors = each(check_compile)
        stages = [
            ("layout", check_layout(hpps, mds)),
            ("hpp", each(check_header)),
            ("md", each(check_doc)),
            ("format", each(check_format)),
            ("compile", compile_errors),
            ("link", None if compile_errors else link.result()),  # would only repeat the compile errors
            ("docs", docs.result()),
        ]

    for stage, errors in stages:
        print(f"{'skip' if errors is None else 'FAIL' if errors else 'ok':4}  {stage}")
        for error in errors or []:
            print("      " + error.replace("\n", "\n      "))
    report_verify_status(load_status(), sys.stdout)

    failed = [stage for stage, errors in stages if errors]
    print(f"\ncheck failed: {', '.join(failed)}" if failed else "\ncheck passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
