# Plan / roadmap

Trainer for classical Czech šifrovačky cipher principles (see README.md
for the user-facing description). This file tracks the implementation
plan; check items off as they land.

## Architecture (settled)

- **Stack**: Python ≥3.12, uv, ty, Textual, pytest; progress JSON via
  platformdirs (`~/.local/share/sifry/progress.json`).
- **Alphabet**: everything normalized to 26 ASCII letters
  (`alphabet.normalize`); user types plain ASCII; 5×5 square drops Q;
  CH is C+H; the diacritic original is shown in the solution reveal.
- **Principle API** (`principles/base.py`): `id`, Czech `name`,
  `implemented`, `letter_order` (order in which levels introduce
  letters), `encode(text) -> str` (canonical text form) and
  `render(text) -> RenderableType` (what the training screen shows —
  defaults to `encode`, visual principles override with Unicode art).
- **Levels** (`levels.py`): 100 per principle, pure function of the
  level number. Letters are introduced gradually: level 1 starts with
  3 letters of `letter_order`, each further letter gets its own
  "nové písmeno" level spread up to level 75; the rest strengthen.
  Level kinds shown to the user: NEW (intro card with the encoding and
  confusable learned letters, tasks ~80 % on the new letter), PRACTICE
  (last ~3 introduced letters preferred), MIX (everything learned),
  WEAK (the user's currently weakest letters). Tasks come from a corpus
  of dictionary words (`words.indexed_words` pre-processes the
  dictionary per letter order at app startup, giving each word its
  frequency rank and needed-letters count); when the learned subset
  spells fewer than 20 words, random letter groups pad the corpus to 20,
  so early levels mix real words with short drills; longer words win
  inside a candidate sample.
  10→1.5 s/char over the 100 levels. Session = 10 tasks and ≥90 %
  accuracy by default (configurable in settings); promote on accuracy
  AND the time limit; never demote automatically.
- **Letter scores** (`progress.py`): attempts/errors both as lifetime
  totals and per-day buckets; the current score of a letter is a
  weighted average of the last ~10 training days (weights = attempts ×
  0.8^age, monkeytype-style), drives task weights and the stats screen.
- **Screens**: overview (table, progress bars, overall %, manual
  `+`/`-`, reset with confirmation) and training (rendered task, live
  timer, feedback with diacritic reveal, session summary, promotion).

## Phase 1 — scaffold + Morse ✅ (done)

- [x] uv project, package layout, tests, ty clean
- [x] alphabet normalization, word list (~230 words), levels, progress
- [x] overview + training screens, Pilot smoke-tested end to end
- [x] Morseovka: full table, `.- / ....` format, simplicity letter order

## Phase 2 — text-based principles ✅ (done)

Each is a small `encode()` + `letter_order` + tests:

- [x] **Číselná abeceda**: a=1…z=26 as plain decimal numbers (`1 8 15`),
      letters separated by spaces, words by ` / `; alphabetical order.
- [x] **Binární čísla**: a=1…z=26 as 5-bit groups (`00001`), letters
      separated by spaces, words by ` / `; alphabetical letter order.
- [x] **Ternární čísla**: a=1…z=26 as 3-trit base-3 groups (`001`).
- [x] **Čtverec 25 písmen** (Polybius): 5×5 row-major without Q,
      letter → `row col` digits (a=11, z=55).
- [x] **Klávesnice**: Czech QWERTZ layout, letter → `row-column`
      (q=1-1, m=3-7); letter order follows the keyboard rows.
- [x] **Braillovo písmo**: `encode` gives dot numbers (a=1, b=12 …);
      `render` draws 2×3 dot cells (`●`/`·`) — first visual principle,
      proves the render abstraction.

## Phase 3 — visual principles ✅ (done)

- [x] **Semafor**: standard position pairs (0=down … 7=down-right,
      as the receiver sees them; {3,7}/{4,5} left for annul/numerals);
      `encode` gives the pair (`0-1`), `render` a 3×3 arm glyph.
- [x] **Vlajková abeceda**: 5×8 colored-cell patterns per flag
      (rich `Text` backgrounds), verified against the ICS designs;
      `encode` gives a short Czech color description.
- [x] **Polský kříž**: velký polský kříž — 3×3 grid, 3 letters per
      cell alphabetically incl. CH (27 slots; CH slot kept so positions
      match the real aid, but never drilled); `encode` gives
      `cell-position` (`1-1`), `render` box-drawing fragment + dot.

## Phase 4 — polish ✅ (done)

- [x] Encoding direction (šifrování): `m` toggles the overview between
      luštění/šifrování; separate progress under `<id>#sifrovani`;
      lenient encoded-input comparison (`normalize_encoded`); 2× time
      limit; flags are `encodable = False` (prose description).
- [x] Per-letter statistics: attempt/error counts per progress key
      (`record_letters`/`letter_weights`, weight = 1 + 3·error rate);
      drills draw letters weighted, word tasks pick the weakest-letter
      candidate from a sample of 8.
- [x] Word list: ~3000 words from the OpenSubtitles 2018 frequency
      corpus (hermitdave/FrequencyWords), frequency-ordered; word
      levels grow max length 4→12 and pool rank 600→3000.
- [x] Settings screen (`n`): session length and required accuracy,
      stored in `settings.json`; progress export/import via
      `sifry --export/--import` (import backs up the old file).
- [x] Packaging: v0.2.0, metadata/classifiers; `uv build` wheel bundles
      the word list and `uvx --from dist/… sifry` runs.

### Release (manual, when desired)

`uv build` → `uv publish` (needs a PyPI token); after that `uvx sifry`
works directly. Consider adding a license first.

## Phase 5 — later ideas

- [x] Statistics screen (`s` on the overview): sessions, best time per
      char, per-letter error rates sorted worst-first; per direction.
- [x] Reveal pause: a wrong answer pauses on the correct solution and
      the next task's timer starts only on Enter.
- [x] Progress-file safety: an unreadable `progress.json` is set aside
      as `progress.json.corrupt` instead of being overwritten.
- [x] Auto-accept: single-word luštění tasks grade themselves once the
      typed answer reaches the target length (stray Enter on an empty
      input is ignored); sentences and šifrování keep Enter.
- [x] Sentence tasks: MIX levels draw 2 words from level 40 and 3 from
      level 70 (`LevelSpec.task_words`), noted in the training header.
- [x] Task variety: each use of a word in a session lowers its
      candidate score (`REPEAT_PENALTY`) so the deterministic
      best-of-sample pick rotates instead of looping the same word,
      and no word of a task repeats in the next one.
- [ ] Session history (per-session log for trends over time).
- [ ] Morse by ear (audio playback) as a third direction.
- [ ] Choose a license and publish to PyPI.

## Phase 6 — gradual letter curriculum ✅ (done)

- [x] Level kinds (NEW/PRACTICE/MIX/WEAK) with intro schedule up to
      level 75; kind + focus letters shown in the training header.
- [x] Intro card on "nové písmeno" levels: rendered encoding of the new
      letter next to the most confusable learned letters (generic
      edit-distance heuristic with a mirror bonus,
      `Principle.confusable_with`).
- [x] Dictionary pre-processing (`words.indexed_words`, cached, warmed
      in `SifryApp.on_mount`); words from level 1, longer words
      preferred via a length bonus in the candidate score.
- [x] Day-bucketed letter stats with recency-weighted current score;
      stats screen shows "Aktuálně" next to lifetime totals; old
      progress files (totals only) still load and weight.

## Verification

`uv run pytest` · `uv run ty check` · `uv run sifry` (manual) ·
Pilot smoke script (overview → train → promote → reset).
