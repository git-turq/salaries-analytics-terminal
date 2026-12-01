import csv
from pathlib import Path

import duckdb
import pytest

from salaries_terminal.config import DB_PATH, PROJECT_ROOT

DATA_FIX_DIR = PROJECT_ROOT / "data_fix" / "other_league"

TARGET = {
    "FROM_LEAGUE": {"arrival_route": "other_league", "arrival_from_is_league": True},
    "FROM_COLLEGE": {"arrival_route": "free_agency", "arrival_from": None},
    "FROM_NBA_TEAM": {"arrival_route": "free_agency", "arrival_from_is_team": True},
    "COMEBACK": {"arrival_route": None, "arrival_from": None},
    "TO_LEAGUE": {"departure_route": "other_league", "departure_to_is_league": True},
    "RETIRED": {"departure_route": "retirement", "departure_to": None},
    "TO_NBA_TEAM": {"departure_route": "free_agency", "departure_to_is_team": True},
    "PREV_LEAGUE": {"arrival_route": "draft", "arrival_from_is_league": True},
    "NO_LEAGUE": {},
    "KEEP": {},
    "UNKNOWN": {},
}


def _code_type(question_type, code):
    if code in ("NO_LEAGUE", "KEEP", "UNKNOWN"):
        return code
    if question_type == "ARRIVAL":
        return code
    if question_type == "DEPARTURE":
        return code
    if question_type == "DRAFT_PREV":
        return code
    return code


def test_answers_applied():
    con = duckdb.connect(str(DB_PATH), read_only=True)

    with open(DATA_FIX_DIR / "other_league_questions.csv", encoding="utf-8-sig") as f:
        questions = list(csv.DictReader(f))
    with open(DATA_FIX_DIR / "other_league_answers.csv", encoding="utf-8-sig") as f:
        answers = list(csv.DictReader(f))

    question_by_id = {q["question_id"]: q for q in questions}

    league_node = {}
    rows = con.execute("SELECT league_id, node_id FROM other_league").fetchall()
    for lid, nid in rows:
        league_node[lid] = nid

    team_node = {}
    rows = con.execute("SELECT team_id, node_id FROM team").fetchall()
    for tid, nid in rows:
        team_node[tid] = nid

    mismatches = []
    for a in answers:
        qid = a["question_id"]
        q = question_by_id.get(qid)
        if q is None:
            mismatches.append(f"{qid}: question not found")
            if len(mismatches) >= 5:
                break
            continue

        stay_id = int(q["stay_id"])
        code = a["code"]
        question_type = q["question_type"]
        league_code = a.get("league_code", "")
        team_code = a.get("team_code", "")

        if code in ("NO_LEAGUE", "KEEP", "UNKNOWN"):
            continue

        if code == "COMEBACK":
            continue

        row = con.execute(
            "SELECT arrival_route, arrival_from, departure_route, departure_to FROM stay WHERE stay_id = ?",
            [stay_id],
        ).fetchone()

        if row is None:
            mismatches.append(f"{qid}: stay {stay_id} not found")
            if len(mismatches) >= 5:
                break
            continue

        arrival_route = row[0]
        arrival_from = row[1]
        departure_route = row[2]
        departure_to = row[3]

        if question_type == "ARRIVAL":
            target = TARGET.get(code, {})
            exp_route = target.get("arrival_route")
            if exp_route is not None and arrival_route != exp_route:
                mismatches.append(
                    f"{qid}: arrival_route={arrival_route}, expected {exp_route}"
                )
            if target.get("arrival_from_is_league"):
                lc = league_code
                if lc == "OTHER":
                    lc = "GBL"
                expected_node = league_node.get(lc)
                if expected_node is not None and arrival_from != expected_node:
                    mismatches.append(
                        f"{qid}: arrival_from={arrival_from}, expected league node {expected_node} for {lc}"
                    )
            if target.get("arrival_from_is_team"):
                expected_node = team_node.get(team_code)
                if expected_node is not None and arrival_from != expected_node:
                    mismatches.append(
                        f"{qid}: arrival_from={arrival_from}, expected team node {expected_node} for {team_code}"
                    )
            if "arrival_from" in target and target["arrival_from"] is None:
                if arrival_from is not None:
                    mismatches.append(
                        f"{qid}: arrival_from={arrival_from}, expected None"
                    )

        elif question_type == "DEPARTURE":
            target = TARGET.get(code, {})
            exp_route = target.get("departure_route")
            if exp_route is not None and departure_route != exp_route:
                mismatches.append(
                    f"{qid}: departure_route={departure_route}, expected {exp_route}"
                )
            if target.get("departure_to_is_league"):
                lc = league_code
                if lc == "OTHER":
                    lc = "GBL"
                expected_node = league_node.get(lc)
                if expected_node is not None and departure_to != expected_node:
                    mismatches.append(
                        f"{qid}: departure_to={departure_to}, expected league node {expected_node} for {lc}"
                    )
            if target.get("departure_to_is_team"):
                expected_node = team_node.get(team_code)
                if expected_node is not None and departure_to != expected_node:
                    mismatches.append(
                        f"{qid}: departure_to={departure_to}, expected team node {expected_node} for {team_code}"
                    )
            if "departure_to" in target and target["departure_to"] is None:
                if departure_to is not None:
                    mismatches.append(
                        f"{qid}: departure_to={departure_to}, expected None"
                    )

        elif question_type == "DRAFT_PREV":
            target = TARGET.get(code, {})
            exp_route = target.get("arrival_route", "draft")
            if arrival_route != exp_route:
                mismatches.append(
                    f"{qid}: arrival_route={arrival_route}, expected {exp_route}"
                )
            if target.get("arrival_from_is_league"):
                lc = league_code
                if lc == "OTHER":
                    lc = "GBL"
                expected_node = league_node.get(lc)
                if expected_node is not None and arrival_from != expected_node:
                    mismatches.append(
                        f"{qid}: arrival_from={arrival_from}, expected league node {expected_node} for {lc}"
                    )

        if len(mismatches) >= 5:
            break

    con.close()
    assert not mismatches, f"First 5 mismatches: {mismatches}"


def test_leagues_present():
    con = duckdb.connect(str(DB_PATH), read_only=True)
    count = con.execute("SELECT count(1) FROM other_league").fetchone()[0]
    assert count == 34, f"Expected 34 rows in other_league, got {count}"
    rows = con.execute(
        "SELECT ol.node_id, n.node_type FROM other_league ol JOIN node n ON ol.node_id = n.node_id"
    ).fetchall()
    for node_id, node_type in rows:
        assert node_type == "league", (
            f"other_league node_id {node_id} has node_type {node_type}, expected 'league'"
        )
    con.close()