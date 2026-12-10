# CraftASM: Module 15 Working Implementation

CraftASM is a Minecraft-inspired 16-bit assembly language implemented as a Python assembler and interpreter. It follows the Module 14 specification: eight registers, 4,096 instruction locations, 64 chest-memory cells, arithmetic/logic operations, branches, jumps, inventory mining/crafting, and decimal output.

## Requirements

- Python 3.10 or newer
- No third-party packages

## Run a program

From this directory:

```bash
python3 craftasm.py examples/program1_mine_and_craft.craft
python3 craftasm.py examples/program2_add_inventory.craft --preload 10=12 --preload 11=8
python3 craftasm.py examples/program3_crafting_loop.craft
```

For machine code:

```bash
python3 craftasm.py examples/program1_mine_and_craft.craft --dump-machine-code
```

## Run automated tests

```bash
python3 -m unittest discover -s tests -v
```

The test suite contains 16 tests covering arithmetic, wrapping, flags-related results, logic, memory, mining, successful and failed crafting, branches, loops, and invalid registers, values, memory addresses, instructions, labels, and recipes.

## Implementation decisions

1. Register and memory values are stored as unsigned 16-bit values and wrap modulo 65,536.
2. A failed `CRAFT` writes `0` to its destination register and leaves inventory unchanged.
3. The Part 1 recipe table refers to `COBBLESTONE` but does not list an item code, so the implementation assigns it internal item code 8. It can be used by preloading inventory in Python, though no `MINE COBBLESTONE` example is required.
4. The world is treated as having an unlimited supply of mineable items. This makes the Part 1 mining examples deterministic.
5. The assembler rejects writes to `r0`, matching the invalid-program requirements. The simulator also forces `r0` back to zero after each instruction.

## Project files

- `craftasm.py` — assembler, decoder, simulator, CLI
- `examples/` — the three Module 14 example programs
- `tests/test_craftasm.py` — automated tests
- `PROGRESS_REPORT.md` — completion status, demonstration results, and deviations

## Sources and Collaboration

The CraftASM language design is based on my Module 14 specification. The implementation was written as a custom Python assembler and interpreter. ChatGPT was used for debugging, test development, and documentation. No external code libraries or third-party packages were used.
