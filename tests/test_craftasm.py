import unittest
from pathlib import Path

from craftasm import CraftASMError, Simulator, assemble_text


class CraftASMTests(unittest.TestCase):
    def run_program(self, source, memory=None):
        sim = Simulator(assemble_text(source), memory)
        sim.run()
        return sim

    def test_add_and_wraparound(self):
        sim = self.run_program("LI r1, 31\nLI r2, 31\nADD r3, r1, r2\nPRINT r3\nHALT")
        self.assertEqual(sim.output, ["62"])

    def test_subtraction_sets_result(self):
        sim = self.run_program("LI r1, 3\nLI r2, 5\nSUB r3, r1, r2\nPRINT r3\nHALT")
        self.assertEqual(sim.output, ["65534"])

    def test_logic_operations(self):
        sim = self.run_program("LI r1, 7\nLI r2, 3\nAND r3, r1, r2\nOR r4, r1, r2\nXOR r5, r1, r2\nPRINT r3\nPRINT r4\nPRINT r5\nHALT")
        self.assertEqual(sim.output, ["3", "7", "4"])

    def test_not(self):
        sim = self.run_program("LI r1, 0\nNOT r2, r1\nPRINT r2\nHALT")
        self.assertEqual(sim.output, ["65535"])

    def test_memory_load_store(self):
        sim = self.run_program("LI r1, 12\nST r1, [5]\nLD r2, [5]\nPRINT r2\nHALT")
        self.assertEqual(sim.output, ["12"])

    def test_mine_and_planks_recipe(self):
        sim = self.run_program("MINE r1, WOOD\nCRAFT r2, PLANKS\nPRINT r1\nPRINT r2\nHALT")
        self.assertEqual(sim.output, ["1", "1"])
        self.assertEqual(sim.inventory["PLANKS"], 4)
        self.assertEqual(sim.inventory["WOOD"], 0)

    def test_failed_crafting(self):
        sim = self.run_program("CRAFT r1, TORCH\nPRINT r1\nHALT")
        self.assertEqual(sim.output, ["0"])

    def test_beq_branch(self):
        sim = self.run_program("LI r1, 2\nLI r2, 2\nBEQ r1, r2, yes\nLI r3, 9\nyes:\nPRINT r3\nHALT")
        self.assertEqual(sim.output, ["0"])

    def test_bne_branch(self):
        sim = self.run_program("LI r1, 2\nLI r2, 3\nBNE r1, r2, yes\nLI r3, 9\nyes:\nPRINT r3\nHALT")
        self.assertEqual(sim.output, ["0"])

    def test_loop_example(self):
        source = Path("examples/program3_crafting_loop.craft").read_text(encoding="utf-8")
        sim = self.run_program(source)
        self.assertEqual(sim.output, ["3", "1"])

    def test_r0_cannot_be_written(self):
        with self.assertRaisesRegex(CraftASMError, "r0 is read-only"):
            assemble_text("LI r0, 1\nHALT")

    def test_invalid_register(self):
        with self.assertRaisesRegex(CraftASMError, "invalid register r8"):
            assemble_text("ADD r8, r1, r2")

    def test_invalid_immediate(self):
        with self.assertRaisesRegex(CraftASMError, "out of range"):
            assemble_text("LI r1, 40")

    def test_invalid_memory_address(self):
        with self.assertRaisesRegex(CraftASMError, "out of range"):
            assemble_text("LD r1, [70]")

    def test_unknown_item_recipe_and_instruction(self):
        cases = [("MINE r1, GOLD", "unknown item"), ("CRAFT r1, DIAMOND", "unknown recipe"), ("FOO r1, r2", "unknown instruction")]
        for source, message in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(CraftASMError, message):
                    assemble_text(source)

    def test_undefined_and_duplicate_labels(self):
        with self.assertRaisesRegex(CraftASMError, "undefined label"):
            assemble_text("JMP missing")
        with self.assertRaisesRegex(CraftASMError, "duplicate label"):
            assemble_text("x:\nHALT\nx:\nHALT")


if __name__ == "__main__":
    unittest.main()
