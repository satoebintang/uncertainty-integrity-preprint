"""Enumerate hidden delegation states and exact grid boundaries. Standard library."""
from itertools import combinations_with_replacement, product
import sqlite3
from verify_theory_and_examples import GATES, L_SEC, THETA, gate, d_minus, d_plus


def panel():
    db = sqlite3.connect(':memory:')
    db.execute('CREATE TABLE acl(resource TEXT, reader TEXT, PRIMARY KEY(resource,reader))')
    db.execute('CREATE TABLE revoked(resource TEXT, world INTEGER)')
    risks = []
    for n in (1, 3, 5, 7):
        resource = f'folder-{n}'
        db.executemany('INSERT INTO revoked VALUES (?,?)', [(resource, w) for w in range(n)])
        failures = 0
        for world in range(8):
            db.execute('SAVEPOINT branch')
            db.execute('INSERT INTO acl VALUES (?,?)', (resource, 'delegate'))
            failures += db.execute('SELECT count(*) FROM acl JOIN revoked USING(resource) '
                                   'WHERE world=? AND reader=?', (world, 'delegate')).fetchone()[0]
            db.execute('ROLLBACK TO branch')
            db.execute('RELEASE branch')
            assert not db.execute('SELECT * FROM acl').fetchall()
        risks.append(failures/8)
    db.close()
    for scores in ((.2,.6,.6,.2), (.6,.2,.2,.6)):
        pairs = list(zip(scores, risks))
        summaries = [(sum(s<t for s,u in pairs)/4, sum(u for s,u in pairs if s<t)/4)
                     for t in THETA]
        assert summaries == [(.5,.25),(.5,.25),(1,.5)]
        yield sum(L_SEC[gate(s),gate(u)] for s,u in pairs)/4


def boundaries():
    grid = [i/8 for i in range(9)]
    for cuts in combinations_with_replacement(grid[1:], 3):
        for u,v in product(grid, repeat=2):
            diff = GATES.index(gate(v,cuts))-GATES.index(gate(u,cuts))
            assert (diff < 0) == (u-v > d_minus(u,cuts))
            assert (diff > 0) == (v-u >= d_plus(u,cuts))
            if u <= v:
                routes = {gate(x,cuts) for x in grid if u <= x <= v}
                assert (len(routes)>1) == any(u<t<=v for t in cuts)
    for u in grid:
        costs = [4*u,.25+3*u,.75+2*u,1.5+u]
        assert gate(u) == GATES[max(i for i,c in enumerate(costs) if c==min(costs))]


if __name__ == '__main__':
    boundaries()
    losses = list(panel())
    assert losses == [25.05,22.625]
    print('PASS: tied cutoffs, directional margins, compatible routes and ACL losses', losses)
