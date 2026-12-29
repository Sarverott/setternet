# Blue team, red team

The **blue team** is the defence written into the code: the shared checks of `guard`, deny by default, and the scans on every commit. The **red team** attacks it on purpose: hostile samples in `tests/redteam/` that every check must refuse.

**Related:** [seiaic-techlab](seiaic-techlab.md), [kill-switch](kill-switch.md)

**Where:** src/seiaic-techlab/seiaic_techlab/guard.py; tests/redteam/; docs/code/blue-team.md
