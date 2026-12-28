# Design: containers of the services vm through podman

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| a container that owns its host | run options | privileged, host namespaces, capabilities, devices refused |
| a host path mounted | volumes | only below the allowed data directory, after resolving `..` and links |
| an image from anywhere | image name | allowed registries only, tag or digest required |
| option injection through a name | name | names checked against a strict pattern; `--` before positional arguments |

## Decisions

- Built on the shared checks of `guard` (change `add-blue-team-checks`), so every part refuses
  the same hostile inputs the same way.
- Its library is an optional extra, imported inside the functions that use it; tests fake it.
