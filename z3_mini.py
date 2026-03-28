#!/usr/bin/env python3
"""z3_mini - Integer linear program solver (branch and bound)."""
import argparse, sys

class ILP:
    def __init__(self):
        self.vars = {}; self.constraints = []; self.objective = None; self.maximize = True
    def var(self, name, lo=None, hi=None):
        self.vars[name] = {"lo": lo, "hi": hi}; return name
    def add_constraint(self, coeffs, op, rhs):
        self.constraints.append((coeffs, op, rhs))
    def set_objective(self, coeffs, maximize=True):
        self.objective = coeffs; self.maximize = maximize
    def _eval(self, coeffs, assignment):
        return sum(coeffs.get(v, 0) * assignment.get(v, 0) for v in self.vars)
    def _feasible(self, assignment):
        for coeffs, op, rhs in self.constraints:
            val = self._eval(coeffs, assignment)
            if op == "<=" and val > rhs + 1e-9: return False
            if op == ">=" and val < rhs - 1e-9: return False
            if op == "==" and abs(val - rhs) > 1e-9: return False
        return True
    def solve(self):
        var_names = list(self.vars.keys())
        domains = []
        for v in var_names:
            lo = self.vars[v]["lo"] if self.vars[v]["lo"] is not None else 0
            hi = self.vars[v]["hi"] if self.vars[v]["hi"] is not None else 100
            domains.append(range(lo, hi + 1))
        best = None; best_val = float("-inf") if self.maximize else float("inf")
        def search(idx, assignment):
            nonlocal best, best_val
            if idx == len(var_names):
                if self._feasible(assignment):
                    val = self._eval(self.objective, assignment) if self.objective else 0
                    if (self.maximize and val > best_val) or (not self.maximize and val < best_val):
                        best_val = val; best = dict(assignment)
                return
            v = var_names[idx]
            for val in domains[idx]:
                assignment[v] = val
                search(idx + 1, assignment)
            del assignment[v]
        search(0, {})
        return best, best_val

def main():
    p = argparse.ArgumentParser(description="ILP solver")
    p.add_argument("--demo", action="store_true", default=True)
    a = p.parse_args()
    ilp = ILP()
    x = ilp.var("x", 0, 10); y = ilp.var("y", 0, 10)
    ilp.add_constraint({"x": 2, "y": 1}, "<=", 14)
    ilp.add_constraint({"x": 1, "y": 2}, "<=", 12)
    ilp.add_constraint({"x": 1, "y": 1}, ">=", 3)
    ilp.set_objective({"x": 3, "y": 5}, maximize=True)
    print("Maximize 3x + 5y")
    print("Subject to: 2x+y<=14, x+2y<=12, x+y>=3, x,y in [0,10]")
    result, val = ilp.solve()
    if result:
        print(f"\nOptimal: {val}")
        for v, value in result.items(): print(f"  {v} = {value}")
    else: print("Infeasible")

if __name__ == "__main__": main()
