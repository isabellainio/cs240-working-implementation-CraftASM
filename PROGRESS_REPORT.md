# CraftASM Module 15 Progress Report

## Status

The proof-of-concept implementation is complete. The approved core instruction set from Module 14 is implemented in a Python assembler and simulator.

## Completed work

- Implemented all 16 opcodes: `ADD`, `SUB`, `AND`, `OR`, `XOR`, `NOT`, `LI`, `LD`, `ST`, `MINE`, `CRAFT`, `BEQ`, `BNE`, `JMP`, `HALT`, and `PRINT`.
- Implemented R-format, I-format, B-format, and J-format 16-bit encoding.
- Implemented labels and relative six-bit branch offsets.
- Implemented eight registers, read-only `r0`, 16-bit wrapping, flags, 64-cell chest memory, and 4,096-instruction bounds.
- Implemented inventory counts, mining, the three specified recipes, and decimal output.
- Added 16 automated tests, including invalid input tests.
- Ran all three Module 14 example programs and recorded their outputs below.

## Demonstration results

| Example | Output | Result |
|---|---|---|
| Mine wood and craft planks | `2`, `1` | Passed |
| Add inventory resources | `20`; memory cell 12 becomes `20` | Passed |
| Conditional crafting loop | `3`, `1` | Passed |

## Test result

Command:

```bash
python3 -m unittest discover -s tests -v
```

Result: **16 tests passed**.

## Blocked work

No required feature is currently blocked.

## Remaining work

The implementation is sufficient for the proof of concept and assignment requirements. Optional future work would include a richer assembler listing, item-name output mode for `PRINT`, and an interactive debugger.

## Design decisions and deviations

The specification names `COBBLESTONE` in the `STONE` recipe but omits it from the item-code table. The implementation gives it code 8 so the recipe remains representable. Mining is unlimited by default because the examples assume items can be mined without a finite world-state input. These decisions are documented in `README.md`.
