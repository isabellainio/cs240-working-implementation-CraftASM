# CraftASM: Module 15 Working Implementation

CraftASM is a Minecraft-inspired 16-bit assembly language implemented as a Python assembler and interpreter. It follows the Module 14 specification, including eight registers, 4,096 instruction locations, 64 chest-memory cells, arithmetic and logic operations, branches, jumps, inventory mining and crafting, and decimal output.

## Requirements

- Python 3.10 or newer
- No third-party packages

## Demonstration Examples

### Example 1: Inventory Addition and Memory Storage

#### Input

The chest memory begins with:

```text
Memory[10] = 12
Memory[11] = 8
```

The program loads both values, adds them, stores the result in memory location 12, and prints the sum.

```asm
LD r1, [10]
LD r2, [11]
ADD r3, r1, r2
ST r3, [12]
PRINT r3
HALT
```

Run command:

```bash
python3 craftasm.py examples/program2_add_inventory.craft --preload 10=12 --preload 11=8
```

#### Expected result

```text
20
```

After execution:

```text
Memory[12] = 20
```

#### Actual result

```text
20
```

The program successfully loaded the two chest values, added them, stored `20` in memory location 12, and printed `20`.

---

### Example 2: Conditional Mining and Crafting Loop

#### Input

The inventory begins with zero wood. The program repeatedly mines wood until the inventory reaches three pieces. It then crafts planks.

```asm
LI r2, 3

mine_loop:
MINE r1, WOOD
BEQ r1, r2, craft_item
JMP mine_loop

craft_item:
CRAFT r3, PLANKS
PRINT r1
PRINT r3
HALT
```

Run command:

```bash
python3 craftasm.py examples/program3_crafting_loop.craft
```

#### Expected result

```text
3
1
```

The expected meaning is:

- `r1 = 3`: three pieces of wood were collected.
- `r3 = 1`: crafting planks succeeded.

#### Actual result

```text
3
1
```

The loop, conditional branch, jump, mining operation, and crafting operation all worked correctly.

---

### Additional Example: Mining Wood and Crafting Planks

#### Input

The inventory begins empty. The program mines wood twice and crafts planks.

```asm
MINE r1, WOOD
MINE r1, WOOD
CRAFT r2, PLANKS
PRINT r1
PRINT r2
HALT
```

Run command:

```bash
python3 craftasm.py examples/program1_mine_and_craft.craft
```

#### Expected result

```text
2
1
```

#### Actual result

```text
2
1
```

The program collected two pieces of wood, successfully crafted planks, and printed the wood count and crafting success value.

## Running the Automated Tests

The project contains 16 automated tests covering normal behavior, edge cases, and invalid input.

Run all tests together:

```bash
python3 -m unittest discover -s tests -v
```

Expected and actual result:

```text
Ran 16 tests

OK
```

### Individual Tests

1. Addition and 16-bit wrapping:

   ```bash
   python3 -m unittest tests.test_craftasm.CraftASMTests.test_add_and_wraparound -v
   ```

2. BEQ conditional branch:

   ```bash
   python3 -m unittest tests.test_craftasm.CraftASMTests.test_beq_branch -v
   ```

3. BNE conditional branch:

   ```bash
   python3 -m unittest tests.test_craftasm.CraftASMTests.test_bne_branch -v
   ```

4. Failed crafting:

   ```bash
   python3 -m unittest tests.test_craftasm.CraftASMTests.test_failed_crafting -v
   ```

5. Invalid immediate value:

   ```bash
   python3 -m unittest tests.test_craftasm.CraftASMTests.test_invalid_immediate -v
   ```

6. Invalid memory address:

   ```bash
   python3 -m unittest tests.test_craftasm.CraftASMTests.test_invalid_memory_address -v
   ```

7. Invalid register:

   ```bash
   python3 -m unittest tests.test_craftasm.CraftASMTests.test_invalid_register -v
   ```

8. Logic operations:

   ```bash
   python3 -m unittest tests.test_craftasm.CraftASMTests.test_logic_operations -v
   ```

9. Conditional crafting loop:

   ```bash
   python3 -m unittest tests.test_craftasm.CraftASMTests.test_loop_example -v
   ```

10. Memory load and store:

    ```bash
    python3 -m unittest tests.test_craftasm.CraftASMTests.test_memory_load_store -v
    ```

11. Mining and crafting planks:

    ```bash
    python3 -m unittest tests.test_craftasm.CraftASMTests.test_mine_and_planks_recipe -v
    ```

12. NOT operation:

    ```bash
    python3 -m unittest tests.test_craftasm.CraftASMTests.test_not -v
    ```

13. Read-only `r0` register:

    ```bash
    python3 -m unittest tests.test_craftasm.CraftASMTests.test_r0_cannot_be_written -v
    ```

14. Subtraction:

    ```bash
    python3 -m unittest tests.test_craftasm.CraftASMTests.test_subtraction_sets_result -v
    ```

15. Undefined and duplicate labels:

    ```bash
    python3 -m unittest tests.test_craftasm.CraftASMTests.test_undefined_and_duplicate_labels -v
    ```

16. Unknown item, recipe, and instruction:

    ```bash
    python3 -m unittest tests.test_craftasm.CraftASMTests.test_unknown_item_recipe_and_instruction -v
    ```

## Displaying Machine Code

To display the assembled 16-bit machine code, run:

```bash
python3 craftasm.py examples/program1_mine_and_craft.craft --dump-machine-code
```

## Implementation Decisions

1. Register and memory values are stored as unsigned 16-bit values and wrap modulo `2^16`.
2. A failed `CRAFT` instruction writes `0` to its destination register and leaves the inventory unchanged.
3. `COBBLESTONE` is assigned item code `8` and is used as the required material for the `STONE` recipe.
4. The world is treated as having an unlimited supply of mineable items, which makes the mining examples deterministic.
5. The assembler rejects writes to `r0`, matching the invalid-program requirements.
6. The simulator forces `r0` back to zero after each instruction.
7. The `--preload` option initializes chest-memory values before a program runs.

## Project Files

- `craftasm.py` — assembler, decoder, simulator, and command-line interface
- `examples/` — the three Module 14 example programs
- `tests/test_craftasm.py` — automated test suite
- `DEMO_OUTPUTS.md` — recorded demonstration outputs
- `PROGRESS_REPORT.md` — completion status, results, and design decisions
- `requirements.txt` — dependency information
