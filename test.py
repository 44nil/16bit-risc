import unittest
from simulator2 import Processor, encode_instruction

class TestRISCProcessor(unittest.TestCase):

    def setUp(self):
        self.processor = Processor()

    def test_register_operations(self):
        """Test basic register operations with ADD and SUB instructions."""
        program = [
            encode_instruction("add R1, R2, R3"),  # R1 = R2 + R3
            encode_instruction("sub R4, R1, R5")   # R4 = R1 - R5
        ]
        self.processor.load_program(program)
        self.processor.register_file.registers[2] = 10
        self.processor.register_file.registers[3] = 5
        self.processor.register_file.registers[5] = 7

        self.processor.run_cycle()  # Execute ADD
        self.assertEqual(self.processor.register_file.registers[1], 15, "ADD failed")

        self.processor.run_cycle()  # Execute SUB
        self.assertEqual(self.processor.register_file.registers[4], 8, "SUB failed")

    def test_memory_operations(self):
        """Test memory operations with LW and SW instructions."""
        program = [
            encode_instruction("sw R2, 4(R3)"),  # Mem[R3 + 4] = R2
            encode_instruction("lw R1, 4(R3)")   # R1 = Mem[R3 + 4]
        ]
        self.processor.load_program(program)
        self.processor.register_file.registers[2] = 42
        self.processor.register_file.registers[3] = 10

        self.processor.run_cycle()  # Execute SW
        self.assertEqual(self.processor.data_memory.load_word(14), 42, "SW failed")

        self.processor.run_cycle()  # Execute LW
        self.assertEqual(self.processor.register_file.registers[1], 42, "LW failed")

    def test_branching(self):
        """Test branch operations with BEQ instruction."""
        program = [
            encode_instruction("beq R1, R2, 2"),  # If R1 == R2, PC += 2 * 2
            encode_instruction("add R3, R4, R5"),
            encode_instruction("sub R6, R7, R0")  # Should skip to here if branch taken
        ]
        self.processor.load_program(program)
        self.processor.register_file.registers[1] = 5
        self.processor.register_file.registers[2] = 5

        self.processor.run_cycle()  # Execute BEQ
        self.assertEqual(self.processor.pc, 8, "Branch failed")

        self.processor.run_cycle()  # Execute skipped instruction
        self.processor.run_cycle()  # Execute SUB
        self.assertEqual(self.processor.EX_MEM.instruction.opcode, 'sub', "SUB not executed")

if __name__ == "__main__":
    unittest.main()
