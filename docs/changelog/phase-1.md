# Phase 1: a proper BOS project

The owner's words, word for word.

## 2026-12-28, the first order

> hi there Cleo! look at that repo here, we for sure need standard stuff related with BOS integrating and other common actions we does usually

## 2026-12-28, the second order

> please initialize also python project with uv as our package manager solution. version in both package.json and pyproject.toml needs version syncing with bump by commitizen controll over messages in commits. commit-per-change and issue-per-feacher/bug/request/inquiry that later on leads to PR-per-issue with branch patterns of `dev-<MEMBER>/<category-LABEL>/<short-explaining-TITLE>` that later lands in `dev/<member>` that later lands in `development` (dev branch per dev and/or PR including branch feacher implementation per issue that can be handled as singular approach). our current license and planning was presented in gist that you can find in `README.md` - that one there is our current milestone, previous notes are placed in further future developing plans, MVP is that exported with `radiokociamuzyka/save-my-chat` firefox extension debate about needs, opSor goods and solid base where we should start that journey: https://gist.github.com/Sarverott/b01414f250f9fbbf0d1d79e3c7150d62

### Q1. Licence

**Decision:** MIT (https://sett.mit-license.org/), "Sett Sarverott A.A.B. @ 2026", from the gist.

### Q2 (first round). The first stack

**Decision:** milestone 1 is the gist's dev lab: KVM/libvirt + OpenTofu + cloud-init,
OpenWrt + WireGuard, Podman + Traefik, Taskfile + uv Python. The layered drafts
(C core, TS nodeclient, Python/Go towerhost, PHP gateway) move to later milestones.

### Q3 (first round). The first transport

**Decision:** WireGuard through the OpenWrt gateway (milestone 1, phase 1).
