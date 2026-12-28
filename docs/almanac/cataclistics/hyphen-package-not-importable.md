# A Python package folder with a hyphen

- **Met:** 2026-12-28, #32, src/setternet renamed to src/seiaic-techlab.
- **Topic:** [code](../solutions/code.md)

## What happened

uv_build refused `module-name = "seiaic-techlab"`; hatchling's `sources` remap built a wheel but no editable install ("Dev mode installations are unsupported when any path rewrite ... changes a prefix").

## Why

An import name is an identifier: a hyphen cannot be imported.

## What to do

- The area keeps the hyphen, the package inside it does not: `src/seiaic-techlab/seiaic_techlab/`, uv_build `module-root = "src/seiaic-techlab"`.
