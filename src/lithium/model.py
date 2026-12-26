"""Old battery packs come off a truck. Is there nickel inside, or iron phosphate?"""

from __future__ import annotations

import math

import numpy as np

RULES = ["label", "gaps", "score", "all"]


class Luck:
    """The same small random generator as in web/model.js."""

    def __init__(self, seed: int):
        self.s = (seed * 2654435761) & 0xFFFFFFFF

    def u(self) -> float:
        self.s = (self.s + 0x6D2B79F5) & 0xFFFFFFFF
        t = self.s
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t = (t ^ (t + ((t ^ (t >> 7)) * (t | 61) & 0xFFFFFFFF))) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296

    def n(self) -> float:
        a, b = self.u(), self.u()
        return math.sqrt(-2 * math.log(1 - a)) * math.cos(2 * math.pi * b)


def truck(c: dict, seed: int, n: int | None = None) -> list[dict]:
    r, out = Luck(seed), []
    for i in range(n or c["packs"]):
        x, s = r.u(), 0
        while s < 2 and x > sum(c["mix"][: s + 1]):
            s += 1
        iron = r.u() < c["iron"][s]
        lo, hi = c["kg"][s]
        kg = lo + (hi - lo) * r.u()
        rows = c["cells_iron" if iron else "cells_nickel"][s]
        row = rows[int(r.u() * len(rows))]
        lo, hi = c["volt_iron" if iron else "volt_nickel"]
        weak, drop = r.u() < c["weak"], r.u()
        volts = row * (lo + (hi - lo) * r.u()) * (1 - 0.35 * drop if weak else 1)
        m, sd = c["dense_iron" if iron else "dense_nickel"]
        dense = m + sd * r.n()
        says, wrong = r.u() < c["label"], r.u() < c["label_wrong"]
        label = 0 if not says else (1 if iron != wrong else -1)  # 1 says iron, -1 says nickel
        out.append({"id": i, "s": s, "iron": iron, "kg": kg, "volts": volts, "dense": dense, "label": label})
    return out


def fits(c: dict, p: dict, iron: bool) -> float:
    """Can a normal row of cells of this kind give this voltage? 1 if yes, falling to 0."""
    lo, hi = c["volt_iron" if iron else "volt_nickel"]
    gap = min(max(k * lo - p["volts"], p["volts"] - k * hi, 0.0) for k in c["cells_iron" if iron else "cells_nickel"][p["s"]])
    return math.exp(-gap)


def signs(c: dict, p: dict) -> list[float]:
    return [1.0, float(p["s"] == 0), float(p["s"] == 1), p["dense"] - 1.7, fits(c, p, True) - fits(c, p, False), float(p["label"])]


def learn(c: dict, seeds: range) -> list[float]:
    """Logistic regression on tested packs from old trucks."""
    t = [p for s in seeds for p in truck(c, s)]
    x = np.array([signs(c, p) for p in t])
    y = np.array([p["iron"] for p in t], float)
    w = np.zeros(x.shape[1])
    for _ in range(25):
        q = 1 / (1 + np.exp(-x @ w))
        w += np.linalg.solve(x.T @ (x * (q * (1 - q))[:, None]) + 1e-3 * np.eye(len(w)), x.T @ (y - q))
    return w.tolist()


def chance(c: dict, w: list[float], p: dict) -> float:
    return 1 / (1 + math.exp(-sum(a * b for a, b in zip(w, signs(c, p)))))


def usual(c: dict, p: dict) -> bool:
    return c["iron"][p["s"]] > 0.5


def decide(c: dict, w: list[float], rule: str, p: dict) -> str:
    if rule == "all":
        return "test"
    if rule in ("label", "gaps"):
        if p["label"]:
            return "iron" if p["label"] > 0 else "nickel"
        return "test" if rule == "gaps" else ("iron" if usual(c, p) else "nickel")
    q = chance(c, w, p)
    risk_iron, risk_nickel = (1 - q) * c["lose_nickel"] * p["kg"], q * c["clean_iron"] * p["kg"]
    if min(risk_iron, risk_nickel) > c["test"]:
        return "test"
    return "iron" if risk_iron < risk_nickel else "nickel"


def bill(c: dict, p: dict, how: str) -> float:
    if how == "test":
        return c["test"]
    if p["iron"] == (how == "iron"):
        return 0.0
    return p["kg"] * (c["clean_iron"] if p["iron"] else c["lose_nickel"])


def play(c: dict, w: list[float], rule: str, seed: int) -> dict:
    ps = truck(c, seed)
    hows = [decide(c, w, rule, p) for p in ps]
    wrong = [h != "test" and p["iron"] != (h == "iron") for p, h in zip(ps, hows)]
    return {"cost": sum(bill(c, p, h) for p, h in zip(ps, hows)), "tests": hows.count("test"), "wrong": sum(wrong)}


def average(c: dict, w: list[float], rule: str, seeds: range) -> dict:
    r = [play(c, w, rule, s) for s in seeds]
    return {k: float(np.mean([x[k] for x in r])) for k in ("cost", "tests", "wrong")}
