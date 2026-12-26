import json
import subprocess
from pathlib import Path

import numpy as np
import pytest
import yaml

from lithium.model import RULES, average, chance, learn, play, truck

ROOT = Path(__file__).resolve().parents[1]
C = yaml.safe_load((ROOT / "config.yml").read_text())


@pytest.fixture(scope="module")
def w():
    return learn(C, range(9001, 9041))


def test_voltage_alone_cannot_tell():
    p = [q for s in range(60) for q in truck(C, s) if q["s"] == 0]
    a, b = (np.median([q["volts"] for q in p if q["iron"] == k]) for k in (True, False))
    assert abs(a - b) < 4


def test_score_costs_least(w):
    r = {k: average(C, w, k, range(1, 101)) for k in RULES}
    assert r["score"]["cost"] < 0.5 * r["all"]["cost"]
    assert r["score"]["cost"] < 0.4 * r["gaps"]["cost"]
    assert r["score"]["tests"] < 40


def test_wrong_labels_hurt_the_simple_rule(w):
    good = {**C, "label_wrong": 0.0}
    assert average(good, w, "gaps", range(1, 60))["wrong"] == 0
    assert average(C, w, "gaps", range(1, 60))["wrong"] > 4


def test_score_is_honest(w):
    p = [q for s in range(200, 300) for q in truck(C, s)]
    near = [q["iron"] for q in p if 0.4 < chance(C, w, q) < 0.6]
    assert 0.35 < np.mean(near) < 0.65


def test_dear_tests_are_used_less(w):
    n = [average({**C, "test": t}, w, "score", range(1, 60))["tests"] for t in (50, 150, 400)]
    assert n[0] > n[1] > n[2]


def test_web_page_gives_the_same_truck(w):
    js = """import{truck,play,RULES}from'./web/model.js';const[c,w]=JSON.parse(process.argv[1]);
    console.log(JSON.stringify(RULES.map(r=>[1,2,3,77].map(s=>{const x=play(c,w,r,truck(c,s));return[x.cost,x.tests,x.wrong]}))))"""
    got = json.loads(subprocess.run(["node", "--input-type=module", "-e", js, json.dumps([C, w])],
                                    cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    for r, row in zip(RULES, got):
        for s, v in zip((1, 2, 3, 77), row):
            x = play(C, w, r, s)
            assert v == pytest.approx([x["cost"], x["tests"], x["wrong"]], rel=1e-9)
