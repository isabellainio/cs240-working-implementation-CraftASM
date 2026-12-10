# Module 15 Demonstration Outputs

Commands were run from the project directory.

## Program 1

```text
$ python3 craftasm.py examples/program1_mine_and_craft.craft
2
1
```

## Program 2

The Part 1 specification says chest slot 10 starts at 12 and slot 11 starts at 8. The CLI supports that setup with `--preload`:

```text
$ python3 craftasm.py examples/program2_add_inventory.craft --preload 10=12 --preload 11=8
20
```

The simulator state after execution is `Memory[12] = 20`.

## Program 3

```text
$ python3 craftasm.py examples/program3_crafting_loop.craft
3
1
```

## Automated tests

```text
Ran 16 tests in 0.002s

OK
```
