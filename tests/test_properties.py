"""Property tests for the shared scripts. Dev only: the skills ship without this folder.
Run: uvx --with hypothesis --with pytest pytest tests -q"""

import sys
import tempfile
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared" / "scripts"))
import arch
import climb
import gates
import machine
import scan
import tracker
import ui

settings.register_profile("ustack", max_examples=200, deadline=None)
settings.load_profile("ustack")

TEXT = st.text(max_size=40)
FILLED = TEXT.filter(lambda s: s.strip())
NAME = st.text(alphabet="abcdefgh", min_size=1, max_size=3)
WORD = st.text(alphabet="abcxyz|: ", min_size=1, max_size=8).map(str.strip).filter(bool)


def closure(nodes, edges):
    """Reachability by fixed point: a second algorithm to judge the scripts' own search."""
    reach = {n: {t for f, t in edges if f == n} for n in nodes}
    changed = True
    while changed:
        changed = False
        for n in nodes:
            more = set().union(*(reach.get(m, set()) for m in reach[n])) - reach[n] if reach[n] else set()
            if more:
                reach[n] |= more
                changed = True
    return reach


# tracker: tasks


@given(st.lists(st.tuples(TEXT, TEXT), max_size=8))
def test_every_added_task_is_read_back(pairs):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "Tasks.md"
        path.write_text("# Tasks\n\n" + tracker.TASK_HEAD)
        ids = [tracker.add(path, phase, title) for phase, title in pairs]
        rows = tracker.tasks(path)
        assert [r[0] for r in rows] == ids == [f"T{i:02d}" for i in range(1, len(pairs) + 1)]
        assert [(r[1], r[2]) for r in rows] == [(tracker.clean(p), tracker.clean(t)) for p, t in pairs]
        assert all(r[3] == "todo" for r in rows)


@given(TEXT)
def test_clean_is_stable_and_fits_one_table_cell(text):
    once = tracker.clean(text)
    assert tracker.clean(once) == once
    assert "|" not in once and len(once.splitlines()) <= 1


@given(st.integers(2, 6), st.data())
def test_setting_one_task_leaves_the_others(n, data):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "Tasks.md"
        path.write_text(tracker.TASK_HEAD)
        for i in range(n):
            tracker.add(path, "p", f"task {i}")
        before = tracker.tasks(path)
        pick = data.draw(st.integers(0, n - 1))
        state = data.draw(st.sampled_from(tracker.TASK_STATES))
        proof = data.draw(TEXT)
        needs_proof = state in ("done", "dropped") and not proof.strip()
        if needs_proof:
            with pytest.raises(SystemExit):
                tracker.set_task(path, before[pick][0], state, proof)
            assert tracker.tasks(path) == before
            return
        tracker.set_task(path, before[pick][0], state, proof)
        after = tracker.tasks(path)
        assert after[pick][3] == state
        assert [r for i, r in enumerate(after) if i != pick] == [r for i, r in enumerate(before) if i != pick]


# tracker: bugs


@given(st.lists(st.tuples(FILLED, FILLED, FILLED), min_size=1, max_size=5))
def test_bug_rows_survive_the_file(rows):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "bugs.csv"
        tracker.save_bugs(path, [])
        for area, origin, issue in rows:
            tracker.bug_add(path, [f"area={area}", f"origin={origin}", f"issue={issue}"])
        got = tracker.bugs(path)
        assert [(r["area"], r["origin"], r["issue"]) for r in got] == rows
        assert [r["id"] for r in got] == [f"B{i:03d}" for i in range(1, len(rows) + 1)]


@given(
    st.sampled_from(tracker.BUG_STATES),
    st.dictionaries(st.sampled_from(["how_reproduced", "fix_verified", "prevention"]), TEXT),
)
def test_a_bug_never_reaches_a_state_without_its_proof_fields(state, extra):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "bugs.csv"
        tracker.save_bugs(path, [])
        bid = tracker.bug_add(path, ["area=a", "origin=o", "issue=i"])
        if state == "fixed" and extra.get("how_reproduced", "").strip():
            extra = dict(extra, how_reproduced="true")
        before = path.read_bytes()
        pairs = [f"status={state}"] + [f"{k}={v}" for k, v in extra.items()]
        try:
            tracker.bug_set(path, bid, pairs)
        except SystemExit:
            assert path.read_bytes() == before
            return
        row = tracker.bugs(path)[0]
        assert row["status"] == state
        assert all(row[k].strip() for k in tracker.NEEDS[state])


# machine


@st.composite
def machines(draw):
    states = draw(st.lists(NAME, min_size=1, max_size=5, unique=True))
    moves = draw(
        st.lists(
            st.tuples(st.sampled_from(states), NAME, st.sampled_from(["", "ok"]), st.sampled_from(states)),
            max_size=8,
        )
    )
    end = draw(st.lists(st.sampled_from(states), max_size=2, unique=True))
    return {"name": "M", "start": states[0], "end": end, "stored": ["none yet"], "moves": moves}


def render(m):
    rows = "\n".join(f"| {f} | {e} | {g} | {t} |" for f, e, g, t in m["moves"])
    return (
        f"## Machine: {m['name']}\nstart: {m['start']}\nend: {', '.join(m['end'])}\nstored: none yet\n\n"
        f"| from | event | guard | to |\n|---|---|---|---|\n{rows}\n"
    )


@given(machines())
def test_a_written_table_reads_back_the_same(m):
    got = machine.parse(render(m))[0]
    assert got["moves"] == m["moves"] and got["start"] == m["start"] and got["end"] == m["end"]


@given(machines(), st.randoms(use_true_random=False))
def test_row_order_does_not_change_the_verdict(m, rnd):
    shuffled = dict(m, moves=rnd.sample(m["moves"], len(m["moves"])))
    assert machine.check(m) == machine.check(shuffled)


@given(machines())
def test_reach_agrees_with_a_second_search(m):
    edges = [(f, t) for f, _, _, t in m["moves"]]
    nodes = {m["start"]} | {x for e in edges for x in e}
    assert machine.reach(m["start"], m["moves"]) == {m["start"]} | closure(nodes, edges)[m["start"]]


def sound(m):
    """The rules of a whole table, written a second way. No early exit: it must agree with check() both ways."""
    edges = [(f, t) for f, _, _, t in m["moves"]]
    nodes = {m["start"]} | {x for e in edges for x in e}
    far, end = closure(nodes, edges), set(m["end"]) - {"none"}
    keys = [mv[:3] for mv in m["moves"]]

    def fine(n):
        has_exit = any(f == n for f, _ in edges)
        return has_exit != (n in end) and (n in end or not end or bool(far[n] & end))

    return (
        bool(m["moves"])
        and bool(m["end"])
        and end <= nodes
        and nodes <= {m["start"]} | far[m["start"]]
        and len(set(keys)) == len(keys)
        and all(fine(n) for n in nodes)
    )


@st.composite
def near_sound(draw):
    """A sound chain, then at most two small edits. Random tables are almost never sound, so they test nothing here."""
    n = draw(st.integers(2, 5))
    states = [f"s{i}" for i in range(n)]
    moves = [(states[i], f"e{i}", "", states[i + 1]) for i in range(n - 1)]
    for _ in range(draw(st.integers(0, 2))):
        edit = draw(st.sampled_from(["add", "drop", "copy", "new"]))
        if edit == "add":
            pool = states + ["extra"]
            moves.append((draw(st.sampled_from(pool)), draw(NAME), "", draw(st.sampled_from(pool))))
        elif edit == "new":
            moves.append((draw(st.sampled_from(states)), draw(NAME), "", "extra"))
        elif edit == "drop" and len(moves) > 1:
            moves.pop(draw(st.integers(0, len(moves) - 1)))
        elif edit == "copy":
            moves.append(draw(st.sampled_from(moves)))
    return {"name": "M", "start": states[0], "end": [states[-1]], "stored": ["none yet"], "moves": moves}


@given(st.one_of(machines(), near_sound()))
def test_the_verdict_is_clean_exactly_when_the_table_is_sound(m):
    assert (machine.check(m) == []) == sound(m)


@given(machines().filter(lambda m: m["moves"]))
def test_the_starter_model_has_one_action_per_row(m):
    body, _ = machine.tla(m)
    assert body.count("\nMove") == len(m["moves"])
    states = {m["start"]} | {f for f, _, _, _ in m["moves"]} | {t for _, _, _, t in m["moves"]}
    assert all(f'"{s}"' in body.split("States ==")[1].splitlines()[0] for s in states)


# gates


@st.composite
def ledgers(draw):
    n = draw(st.integers(1, 4))
    return [
        {"id": f"G{i}", "title": draw(WORD), "RUN": draw(WORD), "WANT": draw(WORD)} for i in range(1, n + 1)
    ]


def ledger_text(gs):
    return "".join(f"- [ ] {g['id']}: {g['title']}\n  RUN: {g['RUN']}\n  WANT: {g['WANT']}\n" for g in gs)


@given(ledgers())
def test_a_ledger_reads_back_what_was_written(gs):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "GATES.md"
        path.write_text(ledger_text(gs))
        got, drops, errors = gates.parse(path)
        assert not errors and not drops
        assert [{k: g[k] for k in ("id", "title", "RUN", "WANT")} for g in got] == gs


@given(ledgers(), st.data())
def test_a_proof_marks_one_gate_and_only_that_gate(gs, data):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "GATES.md"
        path.write_text(ledger_text(gs))
        got = gates.parse(path)[0]
        pick = data.draw(st.integers(0, len(got) - 1))
        gates.write_proof(path, got[pick], gates.digest(got[pick]) + " out now")
        once = path.read_text()
        after = gates.parse(path)[0]
        assert [gates.met(g) for g in after] == [i == pick for i in range(len(after))]
        gates.write_proof(path, after[pick], gates.digest(after[pick]) + " out now")
        assert path.read_text() == once
        gates.write_proof(path, gates.parse(path)[0][pick], "")
        assert path.read_text() == ledger_text(gs)


@given(ledgers(), WORD)
def test_an_edited_gate_loses_its_proof(gs, extra):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "GATES.md"
        path.write_text(ledger_text(gs))
        first = gates.parse(path)[0][0]
        gates.write_proof(path, first, gates.digest(first) + " out now")
        assert gates.met(gates.parse(path)[0][0])
        edited = path.read_text().replace(
            f"  WANT: {first['WANT']}\n", f"  WANT: {first['WANT']}{extra}\n", 1
        )
        path.write_text(edited)
        assert not gates.met(gates.parse(path)[0][0])


PART = st.text(alphabet="ab", min_size=1, max_size=3)


@given(PART, PART, PART, PART)
def test_text_that_moves_between_fields_changes_the_stamp(a, b, c, want):
    left = {"title": f"{a}|{b}", "RUN": c, "WANT": want}
    right = {"title": a, "RUN": f"{b}|{c}", "WANT": want}
    assert gates.digest(left) != gates.digest(right)


# arch


@st.composite
def layer_tables(draw):
    names = draw(
        st.lists(NAME.filter(lambda n: n not in ("layer", "nothing")), min_size=1, max_size=5, unique=True)
    )
    return [
        {"name": n, "path": f"src/{n}", "uses": set(draw(st.lists(st.sampled_from(names), max_size=3)))}
        for n in names
    ]


def layer_text(layers):
    rows = "\n".join(
        f"| {l['name']} | {l['path']} | {', '.join(sorted(l['uses'])) or 'nothing'} |" for l in layers
    )
    return f"## Layers\n\n| layer | path | may use |\n|---|---|---|\n{rows}\n\n## Next\n\n| x | y | z |\n"


@given(layer_tables())
def test_a_layer_table_reads_back_the_same(layers):
    assert arch.parse(layer_text(layers)) == layers


@given(layer_tables())
def test_cycles_agree_with_a_second_search(layers):
    edges = [(l["name"], u) for l in layers for u in l["uses"]]
    far = closure({l["name"] for l in layers}, edges)
    want = sorted(
        f"layer '{l['name']}' is in a dependency cycle" for l in layers if l["name"] in far[l["name"]]
    )
    assert arch.table_only(layers)[0] == want


# scan

IDENT = st.sampled_from(["total", "count", "item", "price", "left", "right"])
STEP = st.tuples(IDENT, IDENT, IDENT).map(lambda t: f"{t[0]} = {t[1]} + {t[2]}")


@given(st.lists(STEP, min_size=1, max_size=6), st.permutations(["aa", "bb", "cc", "dd", "ee", "ff"]))
def test_a_copied_block_with_new_names_still_matches(lines, fresh):
    swap = dict(zip(["total", "count", "item", "price", "left", "right"], fresh))
    renamed = [" ".join(swap.get(w, w) for w in l.split()) for l in lines]
    assert scan.alpha(lines) == scan.alpha(renamed)


CODE_LINE = st.one_of(
    st.just(""),
    STEP,
    st.text(alphabet="abc (){}=;#/?:", max_size=30),
    st.integers(0, 6).flatmap(lambda n: STEP.map(lambda s: "    " * n + s)),
)


@given(st.lists(CODE_LINE, max_size=40), st.integers(0, 3))
def test_shape_findings_point_at_real_lines_and_ignore_trailing_blanks(lines, pad):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "a.py"
        path.write_text("\n".join(lines))
        found = scan.shape(path)
        assert all(1 <= n <= max(len(lines), 1) for _, n, _ in found)
        assert found == sorted(found, key=lambda f: f[1])
        path.write_text("\n".join(lines + [""] * pad))
        assert scan.shape(path) == found


WALLS = st.lists(
    st.one_of(STEP, STEP, STEP, STEP, STEP, STEP, STEP, STEP, STEP, st.just("")), min_size=20, max_size=70
)


@given(WALLS)
def test_a_wall_finding_points_at_the_first_line_of_a_real_wall(lines):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "a.py"
        path.write_text("\n".join(lines))
        starts = [n for kind, n, _ in scan.shape(path) if kind == "cramped_layout"]
    want = [
        i + 1
        for i in range(len(lines) - scan.WALL + 1)
        if all(lines[i : i + scan.WALL]) and (i == 0 or not lines[i - 1])
    ]
    assert starts == want


RISKY = st.sampled_from(
    [
        "eval(user_input)",
        "subprocess.run(cmd, shell=True)",
        "x = 1",
        "os.system(cmd)",
        "requests.get(url, verify=False)",
        "print('ok')",
        "pickle.loads(data)",
    ]
)


@given(st.lists(RISKY, max_size=12), st.integers(1, 4))
def test_a_finding_keeps_its_key_when_lines_above_move(lines, shift):
    keys = sorted(f[5] for f in scan.scan_text("a.py", "\n".join(lines)))
    moved = sorted(f[5] for f in scan.scan_text("a.py", "\n".join([""] * shift + lines)))
    assert keys == moved


def test_the_risky_pool_does_produce_findings():
    assert scan.scan_text("a.py", "subprocess.run(cmd, shell=True)\neval(user_input)")


# climb

NUM = st.floats(allow_nan=False, allow_infinity=False, width=32)


@given(st.sampled_from(["min", "max"]), NUM, NUM, NUM)
def test_better_is_a_strict_order_and_the_bar_holds_for_anything_better(direction, a, b, target):
    card = {"direction": direction, "target": target}
    assert not climb.better(card, a, a)
    assert not (climb.better(card, a, b) and climb.better(card, b, a))
    if climb.done(card, b) and climb.better(card, a, b):
        assert climb.done(card, a)


@given(st.dictionaries(NAME, st.binary(max_size=20), min_size=2, max_size=4), st.data())
def test_the_lock_print_follows_locked_files_only(files, data):
    with tempfile.TemporaryDirectory() as d:
        base = Path(d)
        for name, body in files.items():
            (base / name).write_bytes(body)
        names = sorted(files)
        locked, loose = names[:-1], names[-1]
        was = climb.prints(locked, base)
        assert climb.prints(list(reversed(locked)), base) == was
        (base / loose).write_bytes(files[loose] + b"x")
        assert climb.prints(locked, base) == was
        pick = data.draw(st.sampled_from(locked))
        (base / pick).write_bytes(files[pick] + b"x")
        assert climb.prints(locked, base) != was


# ui: screen scans

BAD_LINES = st.sampled_from(
    [
        '<p className="bg-clip-text">x</p>',
        '<div className="transition-all" />',
        "<li key={index}>x</li>",
        "{items.length && <List />}",
        '<p className="text-[10px]">x</p>',
        "<p>Lorem ipsum dolor</p>",
        '<div className="z-[9999]" />',
    ]
)
CLEAN_LINES = st.sampled_from(["const a = load(b)", "return total + 1", "<p>Orders this week</p>", ""])
MODES = st.sampled_from(["react", "slop"])


def findings(mode, lines):
    return ui.scan_text(mode, "a.tsx", "\n".join(lines) + "\n")


@given(MODES, st.lists(st.one_of(BAD_LINES, CLEAN_LINES), max_size=12))
def test_an_ignore_above_each_finding_hides_all_and_counts_each(mode, lines):
    plain, none = findings(mode, lines)
    hit = {f[3] for f in plain}
    marked = [
        l
        for n, row in enumerate(lines, 1)
        for l in (["// ustack-ignore: checked"] if n in hit else []) + [row]
    ]
    kept, ignored = findings(mode, marked)
    assert none == 0 and kept == [] and ignored == len(plain)


@given(MODES, BAD_LINES, BAD_LINES)
def test_an_ignore_at_the_end_of_a_line_covers_that_line_only(mode, first, second):
    alone, _ = findings(mode, [second])
    kept, _ = findings(mode, [first + "  // ustack-ignore: checked", second])
    assert [f[1] for f in kept] == [f[1] for f in alone]


@given(MODES, st.sampled_from([".tsx", ".ts", ".css", ".html", ".vue"]), st.text(max_size=300))
def test_any_text_scans_without_error_and_points_inside_the_file(mode, ext, text):
    kept, ignored = ui.scan_text(mode, "a" + ext, text)
    assert ignored >= 0 and all(1 <= f[3] <= max(len(text.splitlines()), 1) for f in kept)


@given(st.sampled_from(["seamless", "effortless", "unleash", "supercharge"]), NAME)
def test_a_stock_word_in_code_is_not_copy(word, name):
    assert findings(
        "slop", [f"const {word}{name} = {word}(a, b)", f"import {{ {word} }} from './{name}'"]
    ) == ([], 0)


@given(st.integers(min_value=1, max_value=30), TEXT)
def test_a_bracket_group_ends_at_its_own_closer(depth, tail):
    text = "(" * depth + ")" * depth
    assert ui.balanced(text + tail, 1, "(", ")") == len(text)
