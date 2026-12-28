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

## 2026-12-28, the third order

> yea, push it. after that rename all old notes in `devlog` dir you met at the beggining into same filenames but with prefix `scrapnote-$UNIXUSAT.$orginalfilename` where UNIXUSAT is unix epoch timestamp in miliseconds based on file creation info you can find in metadata stats. i spot that `docs/devlog/VISION.md` does not exist - do you understand basic idea of this all? btw, check devlog and gitignore - this should be commited in branch `dev/Sarverott` then merged into `development` by PR after you merge your own PR into development (all dev branches takes latest development state from shared dev branch area)

## 2026-12-28, ORDERS: answers to Q2-Q6

Word for word from ORDERS.md (committed on `dev/Sarverott`, #2):

> # Q2
>
> wireguard. 
>
> it is build-in into chromeOS as part of native crosh.
>
> ssh tunneling on chromebook is for sure possibble in developer mode but this wipe them to factory setup...
>
> very painfull and more waste of time than i suspected at first when i tries to estabilish tunnel between linux container and host machine chromebook.
>
> and I fail in that process, because reconfiguration of my machine was not the option for at least rest of week then.
>
> based on my latest experience with these outlet minimalistic laptops in my opinion:
> - wireguard was fun and easy
> - ssh tunnel in chromeos was not
>
> but to ssh tunnels we will return on other machines with not that particular OS
>
> # Q3
>
> host machine and full GUI dev VM of ParrotOS
>
> # Q4
>
> for now we makes setternet as proof-of-concept in base minimal single project approach
>
> but BOS remains here repo env project management and dev ruleset book with workflow automation - standard repo as them all
>
> future target will be something like that:
>
> 1. BOS
>   - unified workstation crafting environment
>   - way we does coding
>   - standard dev things and toolset
>   - optimized and organized space of productive creation
> 2. Setternet
>   - universal management of technomantic office zones
>   - ldap + vpn + cosmos sdk + dns and proxies like traefik or ssh tunnelings
>   - routing and networking, infrastructure as code, orchestration etc.
>   - identity, connectivity, ipfs storing, datasets, libraries, scattered knowledge of universe etc.
>   - like AD and GPO in windows-based management or cloude-managed corporal solutions like that with more into federation of cooperative entities and groups that shares ideas, aim to one goal together etc.
> 3. skriptonus
>   - logic structures and control of processes or virtual machines or containers etc.
>   - way that all items of single system handles and interprets else parts
>   - namespace of dark style chantings, demonic names and other mystical interpretations are part of LORE that is important for reinforced contexting of storyline for LLMs to stay on track when they resonates with vibe of technomantic philosophy related to physics of void, Inceptorium Apokryf, Empire of undead cosmos that remains yet alive until any life form remains in void, vision of fairytails about that told at night to children at homes across 1000 stars of scattered people from earth that shares one single dark but beautiful universe... at our farest horison we see longest mission is to reach at scale of Kardashev's level 3.
>   - tools and devices are artefacts and places, services and containers are demonic entities, human users and AI agents are people, because regardles from what and where life emerges: Cognito Ergo Sum
>
> ...huh, that was heavy package of text explanations, but propably it will bring even more questions xD
>
> focus on short scale, that list of future we aim will be splitted later on to phases and we propably will make big rewrittings here and in other of that trio
>
> # Q5
>
> i think that it was answered already, proceede lean if not, if I notice something that while work i spot you misunderstood i will give you further feedback.
>
> # Q6
>
> i think that it was answered also
>
> but i realize that it was not
>
> both package.json and pyproject.toml carries semver number on equal terms
>
> let's agree that bos.json will be source of throught for them both, sounds good?
>
> at least it looks more stable for now... if not then suggest other solutions

### Q2. Chromebook to the home host

**Decision:** WireGuard (built into ChromeOS); SSH tunnels come back on machines with other systems.

### Q3. Where Logseq lives

**Decision:** on the host machine, and in the full-GUI Parrot OS dev VM.

### Q4. Setternet, BOS and Skriptonus

**Decision:** setternet is a single-project proof of concept for now; BOS stays the
repository environment, project management and dev rulebook; the trio's future is in
`docs/devlog/VISION.md`, to be split into phases later. Focus on the short scale.

### Q5. Agents committing here

**Decision:** the lean: Cleo is in `.github/AUTHORS`, working through `dev/Cleo`.

### Q6. Where versions are bumped

**Decision:** `.github/bos.json` `versioning.numbers` is the source of truth; package.json
and pyproject.toml carry the same semver on equal terms. Done by commitizen's `bos`
provider (`src/setternet/_cz.py`). Which branch `task bump` runs on is still open (Q7).

## 2026-12-28, why milestone 1 is a dev lab

> sure, rename it, i made it in a hurry to give you free insight into current concept of it. "my dev lab" was intentional, most of LLMs recognizes namespace of what i does and i am not proud how messy was previous approaches to attempts related with implementations of Setternet... chaos! so i redefines idea by blank "what is needed" and "shortest approachable and usefull stack research" - that what came from this chatting with underestimatet entity begind "google seach ai mode" brings me fresh and clear MVP/PoW project architecture for initial milestone.

## 2026-12-28, the fourth order

> look around now, i renamed some files, so please update them - thank you in advance! try to work on your own and feel free to open issues, close issues, play with PRs and branches as we discussed it already and if you want to rebel against my excentric prompting - just tell me "leave me alone u freak" or "don't talk to me, i have bbad day" ;)

## 2026-12-28, ORDERS: the answer to Q7

Word for word from ORDERS.md (committed on `dev/Sarverott`, #6):

> # Q7
>
> as semver has that pattern: `vX.Y.Z`
> - bump `Z` every PR is merged to `development`
> - bump `Y` when something lands to `master`
> - bump `X` when milestone of repo is reached _(one or more repos integrates behaviour related with github repo automation - we want it here also)_
> - every bump should lounch release creation and it can be handled by pushing into `releasing` branch that is lounching event of that job in github workflow

### Q7. On which branch the version moves

**Decision:** by events, not by commit messages: PATCH for every pull request merged
into `development`, MINOR when something lands on `master` (then `master` goes back
into `development`), MAJOR when a milestone is closed; every bump is pushed to
`releasing` and becomes a GitHub release. Done by `.github/workflows/bump.yml` and
`release.yml` (#9).
## 2026-12-28, INQUIRIES: the readme.md drafts

Word for word from INQUIRIES.md (committed on `dev/Sarverott`, #15):

> ### check all `readme.md` files 
>
> lowercase was intented to be readed
>
> after adopted into TODO can be removed 
>
> each contains draft of feacher (issue-branch-PR-... etc.)

Adopted into TODO.md, phase 3: one issue per draft (#18, #19, #20), and #17 for the setup.

## 2026-12-28, the fifth order

> prepare separed scripts in `scripts/setup/` dir that installs libvirt and OpenTofu, then add task `setup` that lounches `scripts/setup/Taskfile.yml` included into main task file. default task of setup lounches `install:opentofu` and `install:libvirt` but they will be internal tasks not listed when we list main task list of root dir of repo. your draft PR was altered - i attached development relation with issue. let me know when we you will be ready then i will install whatever you need (sudo bypass for you is not yet easy to provide because limitations delivered by providers of this agentic shell client unfortunatelly...)

## 2026-12-28, the sixth order

> about that "still open" - that moment when i spot there "root" and "open" with "serial console on 127.0.0.1:4501" with something accessible from WAN spotted somewhere then "anyone" and "this host" it thrilled me a lot... i rushed to check with netcat, then i turn that all down quickly, but now i see that you done just what we was talking about: first prototype with totally not secured dev demo... cool, good that we does that when we are aware of that and when have heavy WAN fortifying but in release we need to apply in this situation full notice about that it is early unsecured state yet XDDD. let's rewrite README.md with more about what it is and how it works (common readme intro) with more explanatory in `docs/<chapter>/<topic>.md` files, including removal of `docs/readme.md` and writing index of documentation in `docs/README.md`. for begginers friendly place files named `docs/GETTING_STARTED.md` and `docs/INSTALLATION.md` and for comprehensive compedium of knowledge add there dir with our glossary that contains own naming and other specific keywords. after that all then yes, land it and let the first release go.

The draft `docs/readme.md` (Sett), removed by that order, word for word:

> bring comprehensive manuals and docs about this project - this helps focus on details
>
> keep ideas simple
>
> every concept is collection of steps
>
> all that we listed can be implemented step by step, phase by phase
>
> progress can be spotted, measured and it brings conclusions or reflections that leads to further sumarisations and explainings

**Decision:** README.md rewritten with a notice of the early, unsecured state; `docs/README.md`
(index), `docs/GETTING_STARTED.md`, `docs/INSTALLATION.md`, chapters `docs/lab/` and
`docs/workflow/`, `docs/glossary/` (#18). Then `dev/Cleo` lands in `development` and the
first release goes.

## 2026-12-28, the seventh order

> alright, bring it back -_- sorry but in ASAP mode i want at least 32 char (letters big and small, numbers and others chars that can be saw at standard querty keyboard) password generating that you store in that `secrets` dir or `.env.example` that carries things like that with default procedure when this root serial console has no password then if `.env` yet not exists it creates one with same complexity pass... OR... wait, this can has no password if we tunnel it behind SSH - this makes us secured by asymetrical key pair files! well, if ideas can be selectable mode option configured by for example... `.env` as config (if that file not exist it uses example one with it's modes values) and as for logic of things like that i want you to write it in... python for now, later we will use many languages here, but currently we need to rename `src/setternet` into `src/seiaic-techlab` where we will define python control, inspect, managing, adjusting, creation, destruction and controll over our lab. in `src/setternet` i want to place only core codes in C and rust (yes, they will be mixed) and as for build of that core we will be need some cmake stuff and cargo stuff in repo's root dir. go on ^^ i'm curious how you will find that area you receive. hope that it is pleasent and coasy

**Decision:** `LAB_CONSOLE_MODE` in `.env` (defaults in `.env.example`, used when `.env`
is missing; `.env` is made from it by `task lab:up`): **ssh** by default (no TCP port,
the console is a pty only libvirt opens, so remotely only `qemu+ssh://` with a key pair)
or **password** (127.0.0.1, root's password of 32+ printable keyboard characters in
`secrets/console-root.password`; not in `.env.example`, which is committed; only its
hash goes into the image) (#33). The Python control is `src/seiaic-techlab/` with the
package `seiaic_techlab` inside (a hyphen cannot be imported) (#32); `src/setternet/`
holds the C and Rust core, built by `CMakeLists.txt` and `Cargo.toml` in the root (#34).
