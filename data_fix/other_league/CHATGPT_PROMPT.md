# Other-league fix: ChatGPT prompt

## For you (how to run it)

1. Open a new ChatGPT chat (a model with file upload). Upload **both** files from this folder:
   - `other_league_questions.csv`: 1,886 questions about 1,498 players, sorted by player name.
   - `other_league_key.csv`: the only answers it's allowed to give.
2. Paste the prompt below (everything between the two lines).
3. It answers in batches of about 100 rows. After each batch, type **continue**. To start with the most useful rows, you can say "only `priority` = HIGH rows first" (about 994 rows).
4. Paste every batch's rows, in order, into one file, `other_league_answers.csv`, in this folder. Keep the header line from the first batch only.
   - If the chat gets long or slow, start a new chat with the same two files and the prompt, and add: "start at question_id X".
5. When it's done, tell me (or the engineer). A separate data-fix step will check the answers against the key and apply them. Only `high` and `medium` confidence answers get applied. Nothing changes in the database until then.

---

## Prompt to paste

You are helping me correct a professional-basketball transaction database (NBA, 2004-05 to 2025-26). I've uploaded two files:

- **`other_league_questions.csv`**: one row per question. Each row is about one player's stay with one NBA team (`team`, `first_season` to `last_season`) and asks one thing, given in `question_type`:
  - **ARRIVAL**: *where did he come from right before joining this NBA team?* Our record says free agent with no previous team, or nothing at all (`current_record`).
  - **DEPARTURE**: *where did he go right after leaving this NBA team?* Our record says retired, waived with nobody signing him, or nothing.
  - **DRAFT_PREV**: *before he was drafted, did he play professionally in a non-NBA league, and which one?*
  - Context columns to help you identify the player: `birth_year`, `birth_country`, `college`, `age_last_season`, `prev_nba_stay`, `next_nba_stay`.
    - A gap between `last_season` and the next NBA stay often means he played somewhere else in between.
- **`other_league_key.csv`**: the **only** values you may use.
  - Rows with `kind = ANSWER` are the answer codes, with the `question_type`s each one applies to.
  - Rows with `kind = LEAGUE` are the league codes.
  - Rows with `kind = TEAM` are the NBA team codes (use them exactly: BRK, CHO, PHO, NOP…).

**Your job:** using your own basketball knowledge, give the true movement for each question.

### Rules
1. **Exactly one answer row per `question_id`**, in the same order as the file.
2. `code` must be an ANSWER code that's allowed for that row's `question_type`.
   - `FROM_LEAGUE`, `TO_LEAGUE` and `PREV_LEAGUE` need a `league_code` from the key.
   - `FROM_NBA_TEAM` and `TO_NBA_TEAM` need a `team_code`.
   - If the league isn't in the key, use `league_code = OTHER` and write the league's name in `league_detail`.
3. **League = the club's domestic league**, not the European cup it also played in. A Real Madrid stint is `ACB`, not EuroLeague. G League (and the old D-League) is `GLEAGUE`.
4. **The next or previous stop only.** For DEPARTURE, give where he played **next** after leaving that NBA team, even if he came back to the NBA later. For ARRIVAL, give where he played **right before**.
5. **Don't guess.** If you don't actually know, answer `UNKNOWN`; it costs nothing. Never invent a club or a season.
6. `confidence`:
   - `high` = you clearly know this;
   - `medium` = fairly sure;
   - `low` = a hunch.

   Only high and medium will be used.
7. `note`: at most 12 words, e.g. "signed with Panathinaikos summer 2019".

### Work in batches and combine where you can
- The rows are **sorted by player**. Answer all of one player's questions together; they're usually connected (a DEPARTURE abroad is often followed by an ARRIVAL from that league).
- Do **about 100 rows per reply**. Output **only** a CSV code block for those rows, then one line: `Next: row N (question_id X)`. Wait for me to type **continue**.
- Speed up wherever the answer is obvious from what you know. For example, a 36-year-old veteran you know retired → `RETIRED, high`. But judge each row on its own; don't fill a block with the same answer.

### Output format (CSV, header only in the first batch)
```
question_id,code,league_code,team_code,league_detail,club,move_season,confidence,note
```
- `club`: the club's name if known, otherwise blank.
- `move_season`: the season of the move, like `2019-20`, otherwise blank.
- Quote any field that contains a comma.

### Examples (real rows from the file; these are the correct answers)
```
question_id,code,league_code,team_code,league_detail,club,move_season,confidence,note
P-1061001,PREV_LEAGUE,NBL,,,Illawarra Hawks,2023-24,high,NBL Next Stars season before the 2024 draft
P-1053001,PREV_LEAGUE,LBA,,,Virtus Roma,2008-09,high,skipped college to play in Italy
D-684005,TO_LEAGUE,GBL,,,Panathinaikos,2019-20,high,signed with Panathinaikos after Suns stint
D-1304002,TO_LEAGUE,CBA,,,Shanxi Zhongyu,2009-10,high,moved to China after leaving Boston
P-2001,PREV_LEAGUE,ACB,,,FC Barcelona,2012-13,high,drafted while playing for Barcelona in Spain
D-2001,TO_LEAGUE,ACB,,,FC Barcelona,2019-20,high,returned to Spain after OKC
```

Start with the first 100 rows.
