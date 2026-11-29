"""Finite-horizon negotiation with a private, synthetic buyer type."""
from dataclasses import dataclass
from random import Random

PRICES = tuple(range(60, 141, 10))
DAYS = (3, 7, 14)
OFFERS = tuple((price, days) for price in PRICES for days in DAYS)
COSTS = (50, 70, 90)
ROUNDS = 4
RUSH = {3: 18, 7: 7, 14: 0}
WALK = None


@dataclass(frozen=True)
class Scenario:
    cost: int
    value: int
    urgency: int
    aspiration: int


def generate(seed, n):
    rng = Random(seed)
    return [Scenario(rng.choice(COSTS), rng.randint(75, 155),
                     rng.choice((0, 1, 3)), rng.randint(5, 25))
            for _ in range(n)]


def utilities(s, offer):
    price, days = offer
    return price - s.cost - RUSH[days], s.value - price - s.urgency * (days-3)


def feasible(cost):
    return [a for a in OFFERS if a[0]-cost-RUSH[a[1]]>=0]+[WALK]


def accepts(s, offer, turn):
    _, buyer = utilities(s, offer)
    return buyer >= s.aspiration*(ROUNDS-turn-1)/(ROUNDS-1)


def play(s, policy):
    for turn in range(ROUNDS):
        action=policy(s.cost, turn)
        if action is WALK:
            return 0,0,False,turn+1,None
        if action not in feasible(s.cost):
            raise ValueError("Infeasible offer")
        if accepts(s,action,turn):
            seller,buyer=utilities(s,action)
            return seller,buyer,True,turn+1,action
    return 0,0,False,ROUNDS,None


def nash_offer(s):
    """Complete-information reference with zero disagreement utilities."""
    options=[a for a in feasible(s.cost) if a is not None and utilities(s,a)[1]>=0]
    if not options:
        return None
    return max(options,key=lambda a:(utilities(s,a)[0]*utilities(s,a)[1],sum(utilities(s,a))))


def frontier(s):
    points={utilities(s,a) for a in feasible(s.cost) if a is not None and utilities(s,a)[1]>=0}
    points.add((0,0))
    return {p for p in points if not any(q!=p and q[0]>=p[0] and q[1]>=p[1] for q in points)}


def fixed(cost,turn):
    return min(feasible(cost)[:-1],key=lambda a:abs(a[0]-110)+abs(a[1]-7))


def concession(cost,turn):
    target=140-20*turn
    return min(feasible(cost)[:-1],key=lambda a:abs(a[0]-target)+abs(a[1]-7))
