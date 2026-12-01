import argparse
import csv
import sys
from pathlib import Path

import duckdb


DATA_DIR = Path(__file__).parent
ANSWERS_PATH = DATA_DIR / "other_league_answers.csv"
QUESTIONS_PATH = DATA_DIR / "other_league_questions.csv"
KEY_PATH = DATA_DIR / "other_league_key.csv"
DEFAULT_DB = Path("db/nba.duckdb")

_UNSET = object()


def load_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    return rows


def get_league_node_id(key_rows, league_code):
    if league_code == "OTHER":
        league_code = "GBL"
    for r in key_rows:
        if r["kind"] == "LEAGUE" and r["code"] == league_code:
            return int(r["node_id"]), r["name"]
    return None, None


def get_team_node_id(con, team_code):
    r = con.execute(
        "SELECT node_id FROM team WHERE team_id = ?", [team_code]
    ).fetchone()
    return r[0] if r else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--db", default=str(DEFAULT_DB))
    args = parser.parse_args()

    key_rows = load_csv(KEY_PATH)
    answers_rows = load_csv(ANSWERS_PATH)
    questions_rows = load_csv(QUESTIONS_PATH)

    q_map = {}
    for q in questions_rows:
        q_map[q["question_id"]] = {
            "stay_id": int(q["stay_id"]),
            "question_type": q["question_type"],
        }

    con = duckdb.connect(args.db)

    league_inserts = 0
    changes = []
    pts_saved = False

    if args.apply:
        # DuckDB refuses to UPDATE a stay row whose key is referenced by
        # player_teamseason, even for non-key columns, and updating its FK
        # columns (arrival_from / departure_to) fails outright. DuckDB 2.0.1
        # also cannot DROP a FOREIGN KEY constraint. Workaround: empty the
        # referencing table around the fix. The save table is a REAL table so
        # an interrupted run is recoverable by re-running this script (it
        # skips saving when player_teamseason is already empty and always
        # restores before closing).
        pts_count = con.execute(
            "SELECT count(*) FROM player_teamseason").fetchone()[0]
        if pts_count > 0:
            con.execute(
                "CREATE OR REPLACE TABLE meta.pts_v004_save "
                "AS SELECT * FROM player_teamseason")
            con.execute("DELETE FROM player_teamseason")
            pts_saved = True
        con.execute("BEGIN TRANSACTION")
        con.execute(
            "CREATE TABLE IF NOT EXISTS meta.data_fix_log "
            "(fix_name TEXT, question_id TEXT, stay_id INTEGER, "
            "field TEXT, old_value TEXT, new_value TEXT, applied_at TIMESTAMP)")

    try:
        league_key_rows = [r for r in key_rows if r["kind"] == "LEAGUE" and r["code"] != "OTHER"]
        for lr in league_key_rows:
            code = lr["code"]
            node_id = int(lr["node_id"])
            name = lr["name"]
            existing = con.execute(
                "SELECT 1 FROM other_league WHERE league_id = ?", [code]
            ).fetchone()
            if existing is None:
                league_inserts += 1
                if args.apply:
                    con.execute(
                        "INSERT OR IGNORE INTO node(node_id, node_type) VALUES (?, 'league')",
                        [node_id],
                    )
                    con.execute(
                        "INSERT INTO other_league(league_id, node_id, league_name) VALUES (?, ?, ?)",
                        [code, node_id, name],
                    )

        for ar in answers_rows:
            qid = ar["question_id"]
            if qid not in q_map:
                continue
            qinfo = q_map[qid]
            stay_id = qinfo["stay_id"]
            qtype = qinfo["question_type"]
            answer_code = ar["code"]

            arrival_route_target = _UNSET
            arrival_from_target = _UNSET
            departure_route_target = _UNSET
            departure_to_target = _UNSET

            if answer_code in ("KEEP", "NO_LEAGUE", "UNKNOWN"):
                continue

            if qtype == "ARRIVAL":
                if answer_code == "FROM_LEAGUE":
                    lc = ar.get("league_code", "").strip()
                    if lc:
                        nid, _ = get_league_node_id(key_rows, lc)
                        if nid is not None:
                            arrival_route_target = "other_league"
                            arrival_from_target = nid
                elif answer_code == "FROM_COLLEGE":
                    arrival_route_target = "free_agency"
                    arrival_from_target = None
                elif answer_code == "FROM_NBA_TEAM":
                    tc = ar.get("team_code", "").strip()
                    if tc:
                        nid = get_team_node_id(con, tc)
                        if nid is not None:
                            arrival_route_target = "free_agency"
                            arrival_from_target = nid
                elif answer_code == "COMEBACK":
                    arrival_route_target = None
                    arrival_from_target = None

            elif qtype == "DEPARTURE":
                if answer_code == "TO_LEAGUE":
                    lc = ar.get("league_code", "").strip()
                    if lc:
                        nid, _ = get_league_node_id(key_rows, lc)
                        if nid is not None:
                            departure_route_target = "other_league"
                            departure_to_target = nid
                elif answer_code == "RETIRED":
                    departure_route_target = "retirement"
                    departure_to_target = None
                elif answer_code == "TO_NBA_TEAM":
                    tc = ar.get("team_code", "").strip()
                    if tc:
                        nid = get_team_node_id(con, tc)
                        if nid is not None:
                            departure_route_target = "free_agency"
                            departure_to_target = nid

            elif qtype == "DRAFT_PREV":
                if answer_code == "PREV_LEAGUE":
                    lc = ar.get("league_code", "").strip()
                    if lc:
                        nid, _ = get_league_node_id(key_rows, lc)
                        if nid is not None:
                            arrival_from_target = nid

            current = con.execute(
                "SELECT arrival_route, arrival_from, departure_route, departure_to FROM stay WHERE stay_id = ?",
                [stay_id],
            ).fetchone()
            if current is None:
                continue

            cur_arr_route, cur_arr_from, cur_dep_route, cur_dep_to = current

            field_map = {}
            if arrival_route_target is not _UNSET:
                if arrival_route_target != cur_arr_route:
                    field_map["arrival_route"] = (cur_arr_route, arrival_route_target)
            if arrival_from_target is not _UNSET:
                if arrival_from_target != cur_arr_from:
                    field_map["arrival_from"] = (cur_arr_from, arrival_from_target)
            if departure_route_target is not _UNSET:
                if departure_route_target != cur_dep_route:
                    field_map["departure_route"] = (cur_dep_route, departure_route_target)
            if departure_to_target is not _UNSET:
                if departure_to_target != cur_dep_to:
                    field_map["departure_to"] = (cur_dep_to, departure_to_target)

            if not field_map:
                continue

            for field, (old_val, new_val) in field_map.items():
                changes.append(
                    {
                        "question_id": qid,
                        "stay_id": stay_id,
                        "field": field,
                        "old_value": old_val,
                        "new_value": new_val,
                    }
                )

            if args.apply:
                set_clauses = []
                params = []
                for field, (_, new_val) in field_map.items():
                    set_clauses.append(f"{field} = ?")
                    params.append(new_val)
                params.append(stay_id)
                set_sql = ", ".join(set_clauses)
                try:
                    con.execute(
                        f"UPDATE stay SET {set_sql} WHERE stay_id = ?",
                        params,
                    )
                except duckdb.Error as e:
                    raise RuntimeError(
                        f"Error updating stay_id={stay_id} (question_id={qid}): {e}"
                    ) from e

                for field, (old_val, new_val) in field_map.items():
                    con.execute(
                        """INSERT INTO meta.data_fix_log
                           (fix_name, question_id, stay_id, field, old_value, new_value, applied_at)
                           VALUES ('other_league_v0.0.4', ?, ?, ?, CAST(? AS TEXT), CAST(? AS TEXT), now())""",
                        [qid, stay_id, field, old_val, new_val],
                    )

        if args.apply:
            con.execute("COMMIT")

    except Exception:
        if args.apply:
            con.execute("ROLLBACK")
        raise
    finally:
        if args.apply:
            try:
                exists = con.execute(
                    "SELECT count(*) FROM duckdb_tables() "
                    "WHERE schema_name = 'meta' AND table_name = 'pts_v004_save'"
                ).fetchone()[0]
                if exists:
                    saved = con.execute(
                        "SELECT count(*) FROM meta.pts_v004_save").fetchone()[0]
                    pts_now = con.execute(
                        "SELECT count(*) FROM player_teamseason").fetchone()[0]
                    if saved > 0 and pts_now == 0:
                        con.execute(
                            "INSERT INTO player_teamseason "
                            "SELECT * FROM meta.pts_v004_save")
                    con.execute("DROP TABLE meta.pts_v004_save")
                if pts_saved:
                    back = con.execute(
                        "SELECT count(*) FROM player_teamseason").fetchone()[0]
                    if back == 0:
                        raise RuntimeError(
                            "player_teamseason was not restored; "
                            "meta.pts_v004_save still exists")
            finally:
                con.close()
        else:
            con.close()
    code_counts = {}
    for ar in answers_rows:
        qid = ar["question_id"]
        if qid not in q_map:
            continue
        code = ar["code"]
        code_counts[code] = code_counts.get(code, 0) + 1

    field_counts = {}
    for c in changes:
        field_counts[c["field"]] = field_counts.get(c["field"], 0) + 1

    print(f"other_league fix dry run (--apply was {'on' if args.apply else 'OFF'})")
    print()
    print(f"League rows to insert: {league_inserts}")
    print()
    if changes:
        print("Changes by code:")
        code_change_counts = {}
        for c in changes:
            for ar in answers_rows:
                if ar["question_id"] == c["question_id"]:
                    code_change_counts[ar["code"]] = code_change_counts.get(ar["code"], 0) + 1
                    break
        for code, cnt in sorted(code_change_counts.items()):
            print(f"  {code}: {cnt}")
        print()
        print("Changes by column:")
        for field, cnt in sorted(field_counts.items()):
            print(f"  {field}: {cnt}")
        print()
    else:
        print("No changes needed.")
        print()

    print(f"Total changes: {len(changes)}")


if __name__ == "__main__":
    main()
