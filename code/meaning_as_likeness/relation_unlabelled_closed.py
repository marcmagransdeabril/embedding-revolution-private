"""Test 1 of Q3 of the chapter "Meaning as Likeness", second version of the rater of relation_unlabelled.py: a closed list. Is there a relation
that holds for the pairs that both spaces put far apart? In relation_unlabelled.py the rater names relations freely, and a rater that
reads "every relation that you can think of" liberally (the local model) gives far more relations than one that reads it strictly (the
first rater), with names that cannot be compared with the 8 judged relations. Here the rater is given the 8 judged relations, each with
a one-line definition, and for each pair says which of them hold, adds "other: <name>" for a relation that is not on the list, and gives
an empty list when none holds. So "other" means: a relation that no judge names, which is what the question is about.

Sample: the pairs of relation_unlabelled.py (same blinded files and keys), PER_GROUP pairs of each of the 12 groups (the 8 relations of the
control, far, near, random with no relation, random of any kind), the first of balanced_plan() of relation_unlabelled.py, so that they
are among the pairs that the first version of the rater has already labelled (it can be compared pair by pair).
Asks: every pair is asked ASKS times (a new session for opus; another seed for the local model), in batches of BATCH pairs, and a relation
is kept for a pair if it is given in at least a majority of the asks (2 of 3), the names of "other" as written after normalisation. The
rater is pinned (model in the labels header), and so are the sample and the prompt (their hash): the labels of another are refused.
Consolidation: the names of "other" are mapped to canonical names by the same rater in one more pass (MERGE_PROMPT: a name that means one of the 8
relations is mapped to it, the others get a canonical name of the rater's choice); only the names that survive the majority are mapped.

Steps (python relation_unlabelled_closed.py STEP --rater opus|qwen [--per-group N] [--asks K] [--tag T] [--limit B]):
  label (calls the model, resumes where it stopped; ask by ask, so that after the first ask there are labels of every pair),
  consolidate (calls the model), report (no model). `--tag` adds a suffix to the files (for a test). Files in results/:
  closed_labels_<rater>.jsonl, closed_canonical_<rater>.json, relation_unlabelled_closed_<rater>.json and _report.md.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import re
import sys

import numpy as np

import acp_client
import ollama_client
import relation_collapse as rc
import relation_unlabelled as ru
import utils

PER_GROUP, ASKS, BATCH, MERGE_CHUNK = 100, 3, 10, 300
TEMPERATURE = 0.7  # of the local model in the asks of a pair (a seed for each ask)
OTHER = "other:"
DEFINITIONS = {**ru.DEFINITIONS,
               "encyclopedic": "a fact about the world that links them (a country and its capital or its language, an animal and its young, "
                               "a person and an occupation)"}
PROMPT = ("For each pair of English words below, say which of the following relations hold between the two words:\n"
          + "\n".join(f"- {name}: {DEFINITIONS[name]}" for name in rc.RELATIONS)
          + '\nName every relation of the list that holds, written exactly as above. If another relation holds that is not on the list, '
            'give it as "other: <short name>". If no relation holds, give an empty list. Do not use any tool. Answer with one line per pair '
            'and nothing else, each line a JSON object: {"id": "<id>", "relations": ["<name>", ...]}.')
MERGE_PROMPT = ("Below is a list of names of relations that can hold between two words. Some names mean the same relation in other words. "
                "If a name means the same as one of these relations, map it to that relation, written exactly: "
                + ", ".join(rc.RELATIONS) + ". Group the other names that mean the same relation and give each group a canonical name of "
                "your choice. Do not use any tool. Answer with one JSON object, and nothing else, that maps every name of the list, "
                "exactly as written, to its canonical name.")


def files(rater: str, tag: str = "") -> dict:
    s = f"_{rater}{'_' + tag if tag else ''}"
    return {"labels": ru.output(f"closed_labels{s}", "jsonl"), "canonical": ru.output(f"closed_canonical{s}", "json"),
            "report": ru.output(f"relation_unlabelled_closed{s}_report", "md"), "result": f"relation_unlabelled_closed{s}"}


def make_rater(rater: str, seed: int = 0):
    if rater == "qwen":
        return ollama_client.OllamaRater(think=False, seed=seed, temperature=TEMPERATURE)  # at 0 the seed would change nothing
    return acp_client.AcpRater()


# --- sample
def sample(per_group: int) -> tuple[list[tuple[str, str]], dict, dict]:
    """The (run, id) of the sample, the key of every run together and the words of every pair {id: (a, b)}."""
    plan = ru.balanced_plan()
    groups = collections.Counter(json.loads(ru.run_files(run)["key"].read_text())[i]["subset"] for run, i in plan)
    if len(groups) != 12 or min(groups.values()) < per_group:
        raise SystemExit(f"{per_group} pairs per group are not available ({dict(groups)})")
    chosen = plan[: 12 * per_group]
    key, words = {}, {}
    for run in ru.existing_runs():
        key.update(json.loads(ru.run_files(run)["key"].read_text()))
        words.update({r["id"]: (r["word_a"], r["word_b"]) for r in csv.DictReader(ru.run_files(run)["blind"].open())})
    return chosen, key, words


def header(chosen: list[tuple[str, str]], model: str, asks: int) -> dict:
    digest = hashlib.sha256((json.dumps(sorted(i for _, i in chosen)) + PROMPT).encode()).hexdigest()
    return {"sample_prompt_sha256": digest, "model": model, "asks": asks}


# --- labelling
def normalise_relation(name: str) -> str | None:
    """A name of the answer as one of the 8, or as "other: <name>"; None for a name that says that there is none."""
    n = ru.normalise(name)
    if n in rc.RELATIONS:
        return n
    n = n[len(OTHER):].strip() if n.startswith(OTHER) else n  # a name that is not on the list counts as an "other"
    n = n.strip(" :\"'")
    if not n or n in ru.NO_RELATION:
        return None
    return n if n in rc.RELATIONS else f"{OTHER} {n}"


def parse_answer(text: str, ids: list[str]) -> dict[str, list[str]]:
    """The relations of each id of the batch (one JSON object per line); malformed lines, other ids and malformed entries are dropped."""
    found = {}
    for line in text.splitlines():
        line = line.strip().rstrip(",")
        if not line.startswith("{"):
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(item, dict) or item.get("id") not in ids or not isinstance(item.get("relations"), list):
            continue
        found[item["id"]] = sorted({m for r in item["relations"] if isinstance(r, str) and (m := normalise_relation(r))})
    return found


def batch_prompt(batch: list[tuple[str, tuple[str, str]]]) -> str:
    return f"{PROMPT}\n\n" + "\n".join(f"{i}: {a} / {b}" for i, (a, b) in batch)


def read_lines(path) -> tuple[dict, list[dict]]:
    if not path.exists():
        return {}, []
    out = []
    for line in path.read_text().splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:  # a line cut by a stop of the computer: asked again
            break
    return (out[0], out[1:]) if out else ({}, [])


def label(rater: str, per_group: int, asks: int, tag: str = "", limit: int | None = None, make=make_rater) -> int:
    """Every (pair, ask) not yet labelled, ask by ask, BATCH pairs at a time, each batch appended as soon as it is answered. Returns the
    number of batches sent."""
    chosen, key, words = sample(per_group)
    path = files(rater, tag)["labels"]
    model = acp_client.MODEL if rater == "opus" else ollama_client.MODEL
    head = header(chosen, model, asks)
    old, lines = read_lines(path)
    if old and old != head:
        raise SystemExit(f"{path.name} is for another sample, prompt, model or number of asks ({old}); move it away to label this one")
    path.parent.mkdir(exist_ok=True)
    if not old or (path.exists() and not path.read_text().endswith("\n")):  # new file, or drop a line cut by a stop
        path.write_text(json.dumps(head) + "\n" + "".join(json.dumps(x) + "\n" for x in lines))
    done = {(x["id"], x["ask"]) for x in lines}
    ids = [i for _, i in chosen]
    sent = 0
    for ask in range(asks):
        todo = [i for i in ids if (i, ask) not in done]
        with make(rater, seed=ask) as client:
            for start in range(0, len(todo), BATCH):
                if limit is not None and sent >= limit:
                    return sent
                batch = [(i, words[i]) for i in todo[start: start + BATCH]]
                found = parse_answer(client.ask(batch_prompt(batch)), [i for i, _ in batch])
                for item in batch:
                    if item[0] not in found:
                        found.update(parse_answer(client.ask(batch_prompt([item])), [item[0]]))
                with path.open("a") as out:
                    for i, _ in batch:
                        if i in found:
                            out.write(json.dumps({"id": i, "ask": ask, "relations": found[i]}) + "\n")
                sent += 1
                missing = [i for i, _ in batch if i not in found]
                print(f"  ask {ask + 1}, batch {sent}: {len(batch) - len(missing)} of {len(batch)} labelled, "
                      f"{min(start + BATCH, len(todo))} of {len(todo)} of this ask" + (f", missing {missing}" if missing else ""), flush=True)
    return sent


def majority(lines: list[dict], asks: int) -> dict[str, list[str]]:
    """For each id the relations given in at least a majority of its asks (2 of 3), over the asks that were answered; ids without every ask
    are left out."""
    given: dict[str, dict[int, list[str]]] = collections.defaultdict(dict)
    for x in lines:
        given[x["id"]][x["ask"]] = x["relations"]
    need = asks // 2 + 1
    return {i: sorted(n for n, c in collections.Counter(n for r in by.values() for n in r).items() if c >= need)
            for i, by in given.items() if len(by) == asks}


# --- consolidation
def merge_prompt(names: list[str], canonical: list[str]) -> str:
    known = ("\nCanonical names already chosen for other names (use one of them when the relation is the same): "
             + "; ".join(canonical) + "\n") if canonical else ""
    return f"{MERGE_PROMPT}\n{known}\n" + "\n".join(f"- {n}" for n in names)


def consolidate(client, names: list[str], base: dict[str, str] | None = None) -> dict[str, str]:
    """A canonical name for each name of "other" (without the prefix), in chunks of MERGE_CHUNK; the names of `base` keep theirs."""
    mapping = dict(base or {})
    todo = [n for n in sorted(set(names)) if n not in mapping]
    for _ in range(2):  # the names missing from an answer are asked again once
        for start in range(0, len(todo), MERGE_CHUNK):
            chunk = [n for n in todo[start: start + MERGE_CHUNK] if n not in mapping]
            if chunk:
                got = ru.parse_map(client.ask(merge_prompt(chunk, sorted(set(mapping.values()) - set(rc.RELATIONS)))))
                mapping.update({n: got[n] for n in chunk if n in got})
        todo = [n for n in todo if n not in mapping]
    if todo:
        raise SystemExit(f"no canonical name for {len(todo)} names, e.g. {todo[:5]}; run consolidate again")
    return mapping


def other_names(final: dict[str, list[str]]) -> list[str]:
    return sorted({n[len(OTHER):].strip() for rs in final.values() for n in rs if n.startswith(OTHER)})


def step_consolidate(rater: str, per_group: int, asks: int, tag: str) -> None:
    f = files(rater, tag)
    _, lines = read_lines(f["labels"])
    names = other_names(majority(lines, asks))
    base = json.loads(f["canonical"].read_text())["map"] if f["canonical"].exists() else {}
    with make_rater(rater) as client:
        mapping = consolidate(client, names, base)
    f["canonical"].write_text(json.dumps({"map": mapping}, indent=1, sort_keys=True))
    groups: dict[str, list[str]] = {}
    for n, c in mapping.items():
        groups.setdefault(c, []).append(n)
    print(f"{len(mapping)} names of 'other' in {len(groups)} canonical relations:")
    for c, members in sorted(groups.items(), key=lambda g: -len(g[1]))[:40]:
        print(f"  {c}: {', '.join(sorted(members)[:12])}")


# --- report
def final_labels(final: dict[str, list[str]], mapping: dict[str, str]) -> dict[str, list[str]]:
    """The relations of each pair with the names of "other" replaced by their canonical name (one of the 8 stays that relation)."""
    out = {}
    for i, rs in final.items():
        names = set()
        for r in rs:
            if r.startswith(OTHER):
                c = mapping[r[len(OTHER):].strip()]
                names.add(c if c in rc.RELATIONS else f"{OTHER} {c}")
            else:
                names.add(r)
        out[i] = sorted(names)
    return out


def step_report(rater: str, per_group: int, asks: int, tag: str) -> None:
    f = files(rater, tag)
    chosen, key, _ = sample(per_group)
    _, lines = read_lines(f["labels"])
    final = majority(lines, asks)
    ids = [i for _, i in chosen]
    if set(ids) - set(final):
        raise SystemExit(f"{len(set(ids) - set(final))} pairs of the sample lack some ask: run label again")
    mapping = json.loads(f["canonical"].read_text())["map"]
    if set(other_names(final)) - set(mapping):
        raise SystemExit("names of 'other' without a canonical name: run consolidate again")
    labels = final_labels({i: final[i] for i in ids}, mapping)
    names = {n for rs in labels.values() for n in rs}
    result = ru.analyse({i: key[i] for i in ids}, labels, {n: n for n in names | set(rc.RELATIONS)})
    result["model"] = f"{acp_client.MODEL if rater == 'opus' else ollama_client.MODEL} (closed list, {asks} asks, majority)"
    result["asks"], result["per group"] = asks, per_group
    named = {s: np.array([any(n in rc.RELATIONS for n in labels[i]) for i in ids if key[i]["subset"] == s]) for s in ru.OPEN}
    only_other = {s: np.array([bool(labels[i]) and not any(n in rc.RELATIONS for n in labels[i]) for i in ids if key[i]["subset"] == s])
                  for s in ru.OPEN}
    result["named relation"] = {s: ru.rate(v) for s, v in named.items()}
    result["only an other relation"] = {s: ru.rate(v) for s, v in only_other.items()}
    utils.save_results(f["result"], result)
    extra = ["", "## Named against other", "", "| subset | a named relation | only an other relation |", "|---|---|---|"]
    extra += [f"| {s} | {ru.pct(result['named relation'][s])} | {ru.pct(result['only an other relation'][s])} |" for s in ru.OPEN]
    f["report"].write_text(ru.markdown(result, result["model"]) + "\n".join(extra) + "\n")
    c = result["control"]
    print("control (recall, 95% interval):")
    for r in rc.RELATIONS:
        print(f"  {r}: {ru.pct(c['recall'][r])}; any relation {ru.pct(c['any relation'][r])}")
    print(f"  none among all known: {ru.pct(c['none']['all known'])}")
    for s, v in result["open"].items():
        print(f"{s}: {v['pairs']} pairs, with a relation {ru.pct(v['any relation'])}, named {ru.pct(result['named relation'][s])}, "
              f"only other {ru.pct(result['only an other relation'][s])}; "
              + ", ".join(f"{g['relation']} {g['count']}" for g in v["groups"][:8]))
    for k, v in result["differences"].items():
        print(f"  {k}: {100 * v[0]:+.1f} points [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}]")
    print(f"report in {f['report'].name}")


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", nargs="?", choices=["label", "consolidate", "report"])
    parser.add_argument("--rater", choices=["opus", "qwen"], default="qwen")
    parser.add_argument("--per-group", type=int, default=PER_GROUP)
    parser.add_argument("--asks", type=int, default=ASKS)
    parser.add_argument("--tag", default="")
    parser.add_argument("--limit", type=int)
    a = parser.parse_args(argv)
    if a.step is None:  # no model is called: what `make test-code` runs
        print("usage: python relation_unlabelled_closed.py {label | consolidate | report} [--rater qwen|opus] [--per-group N] [--asks K] "
              "[--tag T] [--limit B]")
        return
    if a.step == "label":
        label(a.rater, a.per_group, a.asks, a.tag, a.limit)
        _, lines = read_lines(files(a.rater, a.tag)["labels"])
        print(f"{len(lines)} of {a.per_group * 12 * a.asks} (pair, ask) labelled")
    elif a.step == "consolidate":
        step_consolidate(a.rater, a.per_group, a.asks, a.tag)
    else:
        step_report(a.rater, a.per_group, a.asks, a.tag)


if __name__ == "__main__":
    main(sys.argv[1:])
