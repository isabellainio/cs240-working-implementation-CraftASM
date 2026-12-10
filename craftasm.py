#!/usr/bin/env python3
"""CraftASM assembler and simulator.

CraftASM uses 16-bit instructions, eight 16-bit registers, 64 data-memory
cells, and a small Minecraft-inspired inventory.
"""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

MASK16 = 0xFFFF
SIGN_BIT = 0x8000

REGISTERS = {f"r{i}": i for i in range(8)}
ITEM_CODES = {
    "WOOD": 1,
    "STONE": 2,
    "COAL": 3,
    "IRON": 4,
    "DIAMOND": 5,
    "PLANKS": 6,
    "TORCH": 7,
    "COBBLESTONE": 8,
}

OPCODES = {
    "ADD": 0x0, "SUB": 0x1, "AND": 0x2, "OR": 0x3,
    "XOR": 0x4, "NOT": 0x5, "LI": 0x6, "LD": 0x7,
    "ST": 0x8, "MINE": 0x9, "CRAFT": 0xA, "BEQ": 0xB,
    "BNE": 0xC, "JMP": 0xD, "HALT": 0xE, "PRINT": 0xF,
}


class CraftASMError(Exception):
    """Assembler or simulator error with a user-facing message."""


def u16(value: int) -> int:
    return value & MASK16


def signed(value: int, bits: int) -> int:
    sign = 1 << (bits - 1)
    return value - (1 << bits) if value & sign else value


def reg_number(token: str, *, writing: bool = False) -> int:
    name = token.strip().lower()
    if name not in REGISTERS:
        raise CraftASMError(f"Error: invalid register {token}; registers must be r0-r7")
    number = REGISTERS[name]
    if writing and number == 0:
        raise CraftASMError("Error: r0 is read-only")
    return number


def parse_int(token: str) -> int:
    try:
        return int(token, 0)
    except ValueError as exc:
        raise CraftASMError(f"Error: invalid numeric value {token}") from exc


def item_code(token: str) -> int:
    name = token.strip().upper()
    if name not in ITEM_CODES:
        raise CraftASMError(f"Error: unknown item {token}")
    return ITEM_CODES[name]


RECIPES = {
    "PLANKS": ({"WOOD": 1}, ("PLANKS", 4)),
    "TORCH": ({"COAL": 1, "WOOD": 1}, ("TORCH", 4)),
    "STONE": ({"COBBLESTONE": 1}, ("STONE", 1)),
}


def tokenize(line: str) -> list[str]:
    line = line.split(";", 1)[0].strip()
    if not line:
        return []
    line = line.replace(",", " ").replace("[", " ").replace("]", " ")
    return line.split()


def check_operand_count(mnemonic: str, args: list[str], expected: int) -> None:
    if len(args) != expected:
        raise CraftASMError(f"Error: {mnemonic} requires {expected} operands")


@dataclass
class Assembly:
    words: list[int]
    labels: dict[str, int]
    source_lines: list[str]


class Assembler:
    def __init__(self, source: str):
        self.lines = source.splitlines()
        self.labels: dict[str, int] = {}

    def _clean(self, line: str) -> tuple[str | None, list[str]]:
        text = line.split(";", 1)[0].strip()
        if not text:
            return None, []
        label = None
        if ":" in text:
            label, text = text.split(":", 1)
            label = label.strip()
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", label):
                raise CraftASMError(f"Error: invalid label name {label}")
            text = text.strip()
        return label, tokenize(text)

    def _first_pass(self) -> list[tuple[int, list[str]]]:
        instructions = []
        for line_number, line in enumerate(self.lines, 1):
            label, tokens = self._clean(line)
            if label is not None:
                if label in self.labels:
                    raise CraftASMError("Error: duplicate label name")
                self.labels[label] = len(instructions)
            if tokens:
                instructions.append((line_number, tokens))
        if len(instructions) > 4096:
            raise CraftASMError("Error: program exceeds 4096 instruction-memory locations")
        return instructions

    def assemble(self) -> Assembly:
        instructions = self._first_pass()
        words = [self._encode(line_number, tokens, index) for index, (line_number, tokens) in enumerate(instructions)]
        return Assembly(words, dict(self.labels), self.lines)

    def _encode(self, line_number: int, tokens: list[str], pc: int) -> int:
        mnemonic = tokens[0].upper()
        args = tokens[1:]
        if mnemonic not in OPCODES:
            raise CraftASMError(f"Error: unknown instruction {tokens[0]}")
        op = OPCODES[mnemonic]

        def r(index: int, writing: bool = False) -> int:
            return reg_number(args[index], writing=writing)

        if mnemonic in {"ADD", "SUB", "AND", "OR", "XOR"}:
            check_operand_count(mnemonic, args, 3)
            return (op << 12) | (r(0, True) << 9) | (r(1) << 6) | (r(2) << 3)
        if mnemonic == "NOT":
            check_operand_count(mnemonic, args, 2)
            return (op << 12) | (r(0, True) << 9) | (r(1) << 6)
        if mnemonic == "LI":
            check_operand_count(mnemonic, args, 2)
            value = parse_int(args[1])
            if not -32 <= value <= 31:
                raise CraftASMError(f"Error: immediate value {value} is out of range; valid range is -32 to 31")
            return (op << 12) | (r(0, True) << 9) | (value & 0x3F)
        if mnemonic in {"LD", "ST"}:
            check_operand_count(mnemonic, args, 2)
            address = parse_int(args[1])
            if not 0 <= address <= 63:
                raise CraftASMError(f"Error: memory address {address} is out of range; valid range is 0-63")
            return (op << 12) | (r(0, mnemonic == "LD") << 9) | address
        if mnemonic == "MINE":
            check_operand_count(mnemonic, args, 2)
            return (op << 12) | (r(0, True) << 9) | item_code(args[1])
        if mnemonic == "CRAFT":
            check_operand_count(mnemonic, args, 2)
            if args[1].upper() not in RECIPES:
                raise CraftASMError(f"Error: unknown recipe {args[1]}")
            return (op << 12) | (r(0, True) << 9) | (list(RECIPES).index(args[1].upper()) + 1)
        if mnemonic in {"BEQ", "BNE"}:
            check_operand_count(mnemonic, args, 3)
            if args[2] not in self.labels:
                raise CraftASMError(f"Error: undefined label {args[2]}")
            offset = self.labels[args[2]] - (pc + 1)
            if not -32 <= offset <= 31:
                raise CraftASMError("Error: branch target is outside the 6-bit offset range")
            return (op << 12) | (r(0) << 9) | (r(1) << 6) | (offset & 0x3F)
        if mnemonic == "JMP":
            check_operand_count(mnemonic, args, 1)
            if args[0] not in self.labels:
                try:
                    address = parse_int(args[0])
                except CraftASMError:
                    raise CraftASMError(f"Error: undefined label {args[0]}")
            else:
                address = self.labels[args[0]]
            if not 0 <= address <= 4095:
                raise CraftASMError(f"Error: jump address {address} is out of range")
            return (op << 12) | address
        if mnemonic == "HALT":
            check_operand_count(mnemonic, args, 0)
            return op << 12
        if mnemonic == "PRINT":
            check_operand_count(mnemonic, args, 1)
            return (op << 12) | (r(0) << 9)
        raise CraftASMError(f"Error on line {line_number}: unsupported instruction")


class Simulator:
    def __init__(self, assembly: Assembly, memory: Iterable[int] | None = None, *, max_steps: int = 100000):
        self.program = assembly.words
        self.registers = [0] * 8
        self.memory = [0] * 64 if memory is None else list(memory)
        if len(self.memory) != 64:
            raise ValueError("memory must contain exactly 64 cells")
        self.inventory = {name: 0 for name in ITEM_CODES}
        self.pc = 0
        self.flags = {"Z": 0, "N": 0, "C": 0, "V": 0}
        self.output: list[str] = []
        self.halted = False
        self.steps = 0
        self.max_steps = max_steps

    def _write(self, index: int, value: int) -> None:
        if index != 0:
            self.registers[index] = u16(value)

    def _flags(self, value: int, *, carry: int = 0, overflow: int = 0) -> None:
        value = u16(value)
        self.flags.update(Z=int(value == 0), N=int(bool(value & SIGN_BIT)), C=carry, V=overflow)

    def _arith(self, op: str, a: int, b: int) -> tuple[int, int, int]:
        if op == "ADD":
            result = a + b
            carry = int(result > MASK16)
            overflow = int(((~(a ^ b)) & (a ^ result) & SIGN_BIT) != 0)
        else:
            result = a - b
            carry = int(a < b)
            overflow = int(((a ^ b) & (a ^ result) & SIGN_BIT) != 0)
        return u16(result), carry, overflow

    def _craft(self, recipe: str) -> bool:
        requirements, (result, quantity) = RECIPES[recipe]
        if any(self.inventory[item] < amount for item, amount in requirements.items()):
            return False
        for item, amount in requirements.items():
            self.inventory[item] -= amount
        self.inventory[result] += quantity
        return True

    def run(self) -> list[str]:
        while not self.halted:
            if self.steps >= self.max_steps:
                raise CraftASMError("Simulator error: execution limit exceeded")
            if not 0 <= self.pc < len(self.program):
                raise CraftASMError("Simulator error: program counter outside program")
            instruction = self.program[self.pc]
            self.steps += 1
            next_pc = self.pc + 1
            op = (instruction >> 12) & 0xF
            a = (instruction >> 9) & 0x7
            b = (instruction >> 6) & 0x7
            c = (instruction >> 3) & 0x7
            imm6 = instruction & 0x3F
            if op in {0, 1}:
                result, carry, overflow = self._arith("ADD" if op == 0 else "SUB", self.registers[b], self.registers[c])
                self._write(a, result); self._flags(result, carry=carry, overflow=overflow)
            elif op in {2, 3, 4}:
                result = {2: self.registers[b] & self.registers[c], 3: self.registers[b] | self.registers[c], 4: self.registers[b] ^ self.registers[c]}[op]
                self._write(a, result); self._flags(result)
            elif op == 5:
                result = u16(~self.registers[b]); self._write(a, result); self._flags(result)
            elif op == 6:
                result = signed(imm6, 6); self._write(a, result); self._flags(result)
            elif op == 7:
                if imm6 >= 64: raise CraftASMError("Simulator error: invalid memory access")
                result = self.memory[imm6]; self._write(a, result); self._flags(result)
            elif op == 8:
                if imm6 >= 64: raise CraftASMError("Simulator error: invalid memory access")
                self.memory[imm6] = self.registers[a]
            elif op == 9:
                item = next((name for name, code in ITEM_CODES.items() if code == imm6), None)
                if item is None: raise CraftASMError("Simulator error: invalid item code")
                self.inventory[item] += 1; self._write(a, self.inventory[item])
            elif op == 10:
                recipe = list(RECIPES)[imm6 - 1] if 1 <= imm6 <= len(RECIPES) else None
                if recipe is None: raise CraftASMError("Simulator error: invalid recipe code")
                success = self._craft(recipe); self._write(a, int(success))
            elif op in {11, 12}:
                if (self.registers[a] == self.registers[b]) == (op == 11):
                    next_pc += signed(imm6, 6)
            elif op == 13:
                next_pc = instruction & 0xFFF
            elif op == 14:
                self.halted = True
            elif op == 15:
                self.output.append(str(self.registers[a]))
            self.registers[0] = 0
            self.pc = next_pc
        return self.output


def assemble_text(source: str) -> Assembly:
    return Assembler(source).assemble()


def run_file(path: str, memory: Iterable[int] | None = None) -> Simulator:
    source = Path(path).read_text(encoding="utf-8")
    assembly = assemble_text(source)
    simulator = Simulator(assembly, memory)
    simulator.run()
    return simulator


def main() -> None:
    parser = argparse.ArgumentParser(description="Assemble and run a CraftASM program")
    parser.add_argument("program", help="path to a .craft program")
    parser.add_argument("--dump-machine-code", action="store_true")
    parser.add_argument("--preload", action="append", default=[], metavar="ADDRESS=VALUE",
                        help="initialize a chest-memory cell; may be repeated")
    args = parser.parse_args()
    try:
        assembly = assemble_text(Path(args.program).read_text(encoding="utf-8"))
        if args.dump_machine_code:
            for address, word in enumerate(assembly.words):
                print(f"{address:04d}: {word:016b}")
        memory = [0] * 64
        for assignment in args.preload:
            if "=" not in assignment:
                raise CraftASMError("preload must use ADDRESS=VALUE")
            address_text, value_text = assignment.split("=", 1)
            address, value = int(address_text, 0), int(value_text, 0)
            if not 0 <= address <= 63:
                raise CraftASMError("preload address must be in the range 0-63")
            memory[address] = u16(value)
        simulator = Simulator(assembly, memory)
        for line in simulator.run():
            print(line)
    except CraftASMError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
