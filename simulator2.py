import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from dataclasses import dataclass
from typing import Optional

# -------------------------------
# Instruction Sınıfı
# -------------------------------

@dataclass
class Instruction:
    opcode: str
    rd: Optional[int] = None
    rs: Optional[int] = None
    rt: Optional[int] = None
    shamt: Optional[int] = None
    imm: Optional[int] = None
    address: Optional[int] = None
    raw: Optional[str] = None  # For debugging purposes

    def __str__(self):
        return self.raw if self.raw else f"{self.opcode}"

# -------------------------------
# RegisterFile Sınıfı
# -------------------------------

class RegisterFile:
    def __init__(self):
        self.registers = [0] * 8  # R0 to R7

    def read(self, reg_num: int) -> int:
        if reg_num == 0:
            return 0
        return self.registers[reg_num]

    def write(self, reg_num: int, value: int):
        if reg_num != 0:
            self.registers[reg_num] = value & 0xFFFF  # 16-bit registers
            print(f"Register File: Wrote {value & 0xFFFF} to R{reg_num}")

    def __str__(self):
        reg_str = ', '.join([f"R{idx}:{val}" for idx, val in enumerate(self.registers)])
        return reg_str

# -------------------------------
# Memory Sınıfı
# -------------------------------

class Memory:
    def __init__(self, size: int = 512):
        self.memory = [0] * size  # Byte-addressable

    def load_word(self, address: int) -> int:
        if address < 0 or address + 1 >= len(self.memory):
            raise Exception(f"Memory load error: Address {address} out of range.")
        word = (self.memory[address] << 8) | self.memory[address + 1]
        return word

    def store_word(self, address: int, value: int):
        if address < 0 or address + 1 >= len(self.memory):
            raise Exception(f"Memory store error: Address {address} out of range.")
        self.memory[address] = (value >> 8) & 0xFF
        self.memory[address + 1] = value & 0xFF
        print(f"Memory: Stored word {value:04X} at address {address}")

    def store_byte(self, address: int, value: int):
        if address < 0 or address >= len(self.memory):
            raise Exception(f"Memory store error: Address {address} out of range.")
        self.memory[address] = value & 0xFF
        print(f"Memory: Stored byte {value:02X} at address {address}")

    def load_instructions(self, instruction_list):
        address = 0
        for instr in instruction_list:
            high_byte = (instr >> 8) & 0xFF
            low_byte = instr & 0xFF
            self.store_byte(address, high_byte)
            self.store_byte(address + 1, low_byte)
            print(f"Loaded instruction {instr:04X} as {high_byte:02X} {low_byte:02X} at address {address}")
            address += 2

    def __str__(self):
        mem_str = ' '.join([f"{byte:02X}" for byte in self.memory])
        return mem_str

# -------------------------------
# ControlUnit Sınıfı
# -------------------------------

class ControlUnit:
    def __init__(self):
        # Define opcode mapping
        self.opcode_map = {
            'add': '0000',
            'sub': '0001',
            'and': '0010',
            'or': '0011',
            'slt': '0100',
            'sll': '0101',
            'srl': '0110',
            'addi': '0111',
            'lw': '1000',
            'sw': '1001',
            'beq': '1010',
            'bne': '1011',
            'j': '1100',
            'jal': '1101',
            'jr': '1110',
            'NOP': '1111'  # NOP ekledim
        }

    def get_opcode(self, mnemonic: str) -> str:
        return self.opcode_map.get(mnemonic, 'XXXX')  # XXXX for undefined

    def decode(self, instruction: Instruction):
        # Generate control signals based on instruction opcode
        signals = {
            'RegWrite': '0',
            'MemRead': '0',
            'MemWrite': '0',
            'ALUSrc': '0',
            'Branch': '0',
            'Jump': '0',
            'JumpReg': '0'
        }

        if instruction.opcode in ['add', 'sub', 'and', 'or', 'slt', 'sll', 'srl']:
            signals['RegWrite'] = '1'
        elif instruction.opcode in ['addi', 'lw', 'jal']:
            signals['RegWrite'] = '1'
            if instruction.opcode == 'lw':
                signals['MemRead'] = '1'
            elif instruction.opcode == 'jal':
                signals['Jump'] = '1'
        elif instruction.opcode == 'sw':
            signals['MemWrite'] = '1'
        elif instruction.opcode in ['beq', 'bne']:
            signals['Branch'] = '1'
        elif instruction.opcode == 'j':
            signals['Jump'] = '1'
        elif instruction.opcode == 'jr':
            signals['JumpReg'] = '1'

        return signals

# -------------------------------
# Pipeline Registers Sınıfları
# -------------------------------

@dataclass
class IF_ID:
    instruction: Optional[Instruction] = None
    pc: int = 0

@dataclass
class ID_EX:
    instruction: Optional[Instruction] = None
    pc: int = 0
    rs: Optional[int] = None  # Yeni eklenen özellik
    rt: Optional[int] = None  # Yeni eklenen özellik
    rs_val: int = 0
    rt_val: int = 0
    rd: Optional[int] = None
    imm: Optional[int] = None
    shamt: Optional[int] = None
    control_signals: dict = None  # Yeni alan eklendi

@dataclass
class EX_MEM:
    instruction: Optional[Instruction] = None
    alu_result: int = 0
    rt_val: int = 0
    rd: Optional[int] = None
    control_signals: dict = None  # Yeni alan eklendi

@dataclass
class MEM_WB:
    instruction: Optional[Instruction] = None
    mem_data: int = 0
    alu_result: int = 0
    rd: Optional[int] = None
    control_signals: dict = None  # Yeni alan eklendi

# -------------------------------
# Hazard Detection ve Forwarding Sınıfları
# -------------------------------

class HazardDetectionUnit:
    def detect_data_hazard(self, id_ex: ID_EX, if_id: IF_ID) -> bool:
        # Detect RAW hazard
        if id_ex.rd is not None:
            if (if_id.instruction and id_ex.rd == if_id.instruction.rs) or \
               (if_id.instruction and id_ex.rd == if_id.instruction.rt):
                return True
        return False

class ForwardingUnit:
    def forward(self, ex_mem: EX_MEM, mem_wb: MEM_WB, current_ex: ID_EX):
        # Simple forwarding logic
        forwarded_rs = ex_mem.alu_result if ex_mem.rd == current_ex.rs else None
        forwarded_rt = mem_wb.alu_result if mem_wb.rd == current_ex.rt else None
        return forwarded_rs, forwarded_rt

# -------------------------------
# Processor Sınıfı
# -------------------------------

class Processor:
    def __init__(self):
        self.register_file = RegisterFile()
        self.instruction_memory = Memory()
        self.data_memory = Memory()
        self.control_unit = ControlUnit()
        self.pc = 0  # Program Counter starts at 0
        self.program_size = 0  # Size of the loaded program in bytes

        # Initialize pipeline registers
        self.IF_ID = IF_ID()
        self.ID_EX = ID_EX()
        self.EX_MEM = EX_MEM()
        self.MEM_WB = MEM_WB()

        # Hazard units
        self.hazard_unit = HazardDetectionUnit()
        self.forwarding_unit = ForwardingUnit()

        # Clock cycle
        self.cycle = 0

        # Halt flag
        self.halted = False

        # Stall flag
        self.stall = False  # Yeni eklenen bayrak

        # GUI Callback
        self.update_callback = None

        # Log list
        self.logs = []  # Yeni eklenen log listesi

    def load_program(self, instruction_list):
        self.instruction_memory = Memory()  # Reset instruction memory
        self.instruction_memory.load_instructions(instruction_list)
        self.pc = 0  # Reset PC
        self.program_size = len(instruction_list) * 2  # Each instruction is 2 bytes

        # Reset pipeline registers
        self.IF_ID = IF_ID()
        self.ID_EX = ID_EX()
        self.EX_MEM = EX_MEM()
        self.MEM_WB = MEM_WB()

        # Reset other flags
        self.cycle = 0
        self.halted = False
        self.stall = False  # Reset stall bayrağı

        # Clear logs
        self.logs = []

    def set_update_callback(self, callback):
        self.update_callback = callback

    def log(self, message: str):
        self.logs.append(message)
        # `update_callback` çağrısını kaldırdığınızdan emin olun
        # if self.update_callback:
        #     self.update_callback()

    def fetch(self):
        if self.stall:
            self.log("Fetch: Stalling fetch due to hazard.")
            # Stall durumunda yeni talimat fetch etme
            self.stall = False  # Stall bayrağını sıfırla
            return

        if self.pc < self.program_size:
            try:
                instr_word = self.instruction_memory.load_word(self.pc)
                # Decode instruction word into Instruction object
                instruction = self.decode_instruction(instr_word, log=True)
                self.IF_ID = IF_ID(instruction=instruction, pc=self.pc)
                self.log(f"IF: Fetched instruction {instruction} at PC {self.pc}")
                self.pc += 2  # Increment PC by 2 bytes
            except Exception as e:
                self.log(f"Fetch Error: {e}")
                self.IF_ID = IF_ID(instruction=None, pc=self.pc)
                self.halted = True
        else:
            self.IF_ID = IF_ID(instruction=None, pc=self.pc)
            self.halted = True
            self.log("Fetch: No more instructions. Halting.")

    def decode_instruction(self, instr_word: int, log=True) -> Instruction:
        opcode = (instr_word & 0xF000) >> 12
        opcode_map_rev = {
            0x0: 'add',
            0x1: 'sub',
            0x2: 'and',
            0x3: 'or',
            0x4: 'slt',
            0x5: 'sll',
            0x6: 'srl',
            0x7: 'addi',
            0x8: 'lw',
            0x9: 'sw',
            0xA: 'beq',
            0xB: 'bne',
            0xC: 'j',
            0xD: 'jal',
            0xE: 'jr',
            0xF: 'NOP'
        }
        mnemonic = opcode_map_rev.get(opcode, 'NOP')
        if log:
            self.log(f"Decoding Instruction: {instr_word:04X} as {mnemonic}")

        if mnemonic in ['add', 'sub', 'and', 'or', 'slt']:
            rd = (instr_word & 0x0E00) >> 9
            rs = (instr_word & 0x01C0) >> 6
            rt = (instr_word & 0x0038) >> 3
            return Instruction(opcode=mnemonic, rd=rd, rs=rs, rt=rt, raw=f"{mnemonic} R{rd}, R{rs}, R{rt}")
        elif mnemonic in ['sll', 'srl']:
            rd = (instr_word & 0x0E00) >> 9
            rt = (instr_word & 0x01C0) >> 6
            shamt = (instr_word & 0x0038) >> 3
            return Instruction(opcode=mnemonic, rd=rd, rt=rt, shamt=shamt, raw=f"{mnemonic} R{rd}, R{rt}, {shamt}")
        elif mnemonic in ['addi', 'beq', 'bne']:
            rt = (instr_word & 0x0E00) >> 9
            rs = (instr_word & 0x01C0) >> 6
            imm = instr_word & 0x003F
            # Sign-extend immediate if necessary
            if imm & 0x20:
                imm -= 0x40
            return Instruction(opcode=mnemonic, rs=rs, rt=rt, imm=imm, raw=f"{mnemonic} R{rt}, R{rs}, {imm}")
        elif mnemonic in ['lw', 'sw']:
            rt = (instr_word & 0x0E00) >> 9
            rs = (instr_word & 0x01C0) >> 6
            imm = instr_word & 0x003F
            # Sign-extend immediate if necessary
            if imm & 0x20:
                imm -= 0x40
            return Instruction(opcode=mnemonic, rs=rs, rt=rt, imm=imm, raw=f"{mnemonic} R{rt}, {imm}(R{rs})")
        elif mnemonic in ['j', 'jal']:
            address = instr_word & 0x0FFF
            return Instruction(opcode=mnemonic, address=address, raw=f"{mnemonic} {address}")
        elif mnemonic == 'jr':
            rs = (instr_word & 0x0E00) >> 9
            return Instruction(opcode=mnemonic, rs=rs, raw=f"{mnemonic} R{rs}")
        else:
            return Instruction(opcode='NOP', raw='NOP')

    def execute(self):
        if not self.ID_EX.instruction:
            self.EX_MEM = EX_MEM()
            self.log("EX: No instruction to execute.")
            return

        # Forwarding
        forwarded_rs, forwarded_rt = self.forwarding_unit.forward(self.EX_MEM, self.MEM_WB, self.ID_EX)
        rs_val = forwarded_rs if forwarded_rs is not None else self.ID_EX.rs_val
        rt_val = forwarded_rt if forwarded_rt is not None else self.ID_EX.rt_val

        instr = self.ID_EX.instruction
        alu_result = 0
        self.log(f"EX: Executing instruction {instr}")

        # Simple ALU operations
        if instr.opcode == 'add':
            alu_result = (rs_val + rt_val) & 0xFFFF
        elif instr.opcode == 'sub':
            alu_result = (rs_val - rt_val) & 0xFFFF
        elif instr.opcode == 'and':
            alu_result = rs_val & rt_val
        elif instr.opcode == 'or':
            alu_result = rs_val | rt_val
        elif instr.opcode == 'slt':
            alu_result = 1 if rs_val < rt_val else 0
        elif instr.opcode == 'sll':
            if self.ID_EX.shamt is None:
                self.log("EX Error: sll instruction missing shamt")
                raise ValueError("sll instruction missing shamt")
            alu_result = (rt_val << self.ID_EX.shamt) & 0xFFFF  # 16-bit
        elif instr.opcode == 'srl':
            if self.ID_EX.shamt is None:
                self.log("EX Error: srl instruction missing shamt")
                raise ValueError("srl instruction missing shamt")
            alu_result = (rt_val >> self.ID_EX.shamt) & 0xFFFF  # 16-bit
        elif instr.opcode in ['addi', 'lw', 'sw', 'beq', 'bne']:
            alu_result = (rs_val + self.ID_EX.imm) & 0xFFFF  # 16-bit
        elif instr.opcode in ['j', 'jal', 'jr', 'NOP']:
            alu_result = 0  # No ALU operation
        else:
            alu_result = 0  # Undefined instructions treated as NOP

        self.EX_MEM = EX_MEM(
            instruction=instr,
            alu_result=alu_result,
            rt_val=rt_val,
            rd=self.ID_EX.rd,
            control_signals=self.ID_EX.control_signals  # Control signals aktarılıyor
        )
        self.log(f"EX: ALU Result = {alu_result:04X}")

    def memory_access(self):
        if not self.EX_MEM.instruction:
            self.MEM_WB = MEM_WB()
            self.log("MEM: No instruction to access memory.")
            return

        instr = self.EX_MEM.instruction
        mem_data = 0
        self.log(f"MEM: Accessing memory for instruction {instr}")

        if instr.opcode == 'lw':
            try:
                mem_data = self.data_memory.load_word(self.EX_MEM.alu_result)
                self.log(f"MEM: Loaded data {mem_data} from address {self.EX_MEM.alu_result}")
            except Exception as e:
                self.log(f"MEM Error: {e}")
                mem_data = 0
        elif instr.opcode == 'sw':
            try:
                self.data_memory.store_word(self.EX_MEM.alu_result, self.EX_MEM.rt_val)
                self.log(f"MEM: Stored data {self.EX_MEM.rt_val} to address {self.EX_MEM.alu_result}")
                print(f"Memory: Stored word {self.EX_MEM.rt_val:04X} at address {self.EX_MEM.alu_result}")
            except Exception as e:
                self.log(f"MEM Error: {e}")
        elif instr.opcode == 'jal':
            # Store return address in R7
            self.register_file.write(7, self.EX_MEM.alu_result)
            self.log(f"MEM: Stored return address {self.EX_MEM.alu_result} in R7")
        elif instr.opcode == 'jr':
            target_address = self.register_file.read(instr.rs)
            self.pc = target_address
            # Flush pipeline stages
            self.IF_ID = IF_ID()
            self.ID_EX = ID_EX()
            self.EX_MEM = EX_MEM()
            self.log(f"MEM: Jump Register to address {self.pc}")
            return
        # Other instructions do not access memory

        # Ensure control_signals is always a dict, even for NOPs
        if instr.opcode == 'NOP':
            control_signals = {
                'RegWrite': '0',
                'MemRead': '0',
                'MemWrite': '0',
                'ALUSrc': '0',
                'Branch': '0',
                'Jump': '0',
                'JumpReg': '0'
            }
        else:
            control_signals = self.EX_MEM.control_signals

        self.MEM_WB = MEM_WB(
            instruction=instr,
            mem_data=mem_data,
            alu_result=self.EX_MEM.alu_result,
            rd=self.EX_MEM.rd,
            control_signals=control_signals  # Control signals aktarılıyor
        )
        self.log(f"MEM: MEM_WB updated with mem_data={mem_data:04X}, alu_result={self.EX_MEM.alu_result:04X}, rd={self.EX_MEM.rd}")

    def write_back(self):
        if not self.MEM_WB.instruction:
            self.log("WB: No instruction to write back.")
            return

        instr = self.MEM_WB.instruction
        self.log(f"WB: Writing back for instruction {instr}")

        # Use control signals from MEM_WB
        control_signals = self.MEM_WB.control_signals

        # Güvenlik kontrolü: control_signals None değilse kullan, aksi halde tüm sinyalleri '0' yap
        if control_signals is None:
            self.log("WB: Control signals are None. Using default '0's.")
            control_signals = {
                'RegWrite': '0',
                'MemRead': '0',
                'MemWrite': '0',
                'ALUSrc': '0',
                'Branch': '0',
                'Jump': '0',
                'JumpReg': '0'
            }

        if control_signals.get('RegWrite') == '1':
            if instr.opcode in ['add', 'sub', 'and', 'or', 'slt', 'sll', 'srl']:
                self.register_file.write(self.MEM_WB.rd, self.MEM_WB.alu_result)
                self.log(f"WB: Wrote {self.MEM_WB.alu_result} to R{self.MEM_WB.rd}")
            elif instr.opcode == 'addi':
                self.register_file.write(instr.rt, self.MEM_WB.alu_result)
                self.log(f"WB: Wrote {self.MEM_WB.alu_result} to R{instr.rt}")
            elif instr.opcode == 'lw':
                self.register_file.write(instr.rt, self.MEM_WB.mem_data)
                self.log(f"WB: Wrote {self.MEM_WB.mem_data} to R{instr.rt}")
            elif instr.opcode == 'jal':
                self.register_file.write(7, self.MEM_WB.alu_result)
                self.log(f"WB: Wrote {self.MEM_WB.alu_result} to R7")
        # sw, beq, bne, j, jr, NOP gibi talimatlar write back yapmaz

    def decode(self):
        if not self.IF_ID.instruction:
            self.ID_EX = ID_EX()
            self.log("ID: No instruction to decode.")
            return

        # Data hazard detection
        if self.hazard_unit.detect_data_hazard(self.ID_EX, self.IF_ID):
            self.log("ID: Data hazard detected. Stalling pipeline.")
            # Implement stalling by inserting NOP into ID_EX with all control signals '0'
            self.ID_EX = ID_EX(
                instruction=Instruction(opcode='NOP', raw='NOP'),
                control_signals={
                    'RegWrite': '0',
                    'MemRead': '0',
                    'MemWrite': '0',
                    'ALUSrc': '0',
                    'Branch': '0',
                    'Jump': '0',
                    'JumpReg': '0'
                }
            )
            self.stall = True  # Stall bayrağını ayarla
            return
        else:
            self.stall = False  # Stall bayrağını sıfırla

        instr = self.IF_ID.instruction
        self.log(f"ID: Decoding instruction {instr}")

        # Read registers
        rs_val = self.register_file.read(instr.rs) if instr.rs is not None else 0
        rt_val = self.register_file.read(instr.rt) if instr.rt is not None else 0
        self.log(f"ID: Read R{instr.rs} = {rs_val}, R{instr.rt} = {rt_val}")

        # Generate control signals
        control_signals = self.control_unit.decode(instr)

        # Handle control signals, forwarding, etc. (simplified)
        self.ID_EX = ID_EX(
            instruction=instr,
            pc=self.IF_ID.pc,
            rs=instr.rs,  # Yeni eklenen özellik
            rt=instr.rt,  # Yeni eklenen özellik
            rs_val=rs_val,
            rt_val=rt_val,
            rd=instr.rd,
            imm=instr.imm,
            shamt=instr.shamt,
            control_signals=control_signals  # Control signals ekleniyor
        )

        # Handle branches
        if instr.opcode in ['beq', 'bne']:
            if (instr.opcode == 'beq' and rs_val == rt_val) or \
               (instr.opcode == 'bne' and rs_val != rt_val):
                # Branch taken
                branch_target = self.ID_EX.pc + (self.ID_EX.imm * 2)
                self.pc = branch_target
                # Flush IF_ID
                self.IF_ID = IF_ID()
                # Insert NOP into ID_EX to handle control hazard with all control signals '0'
                self.ID_EX = ID_EX(
                    instruction=Instruction(opcode='NOP', raw='NOP'),
                    control_signals={
                        'RegWrite': '0',
                        'MemRead': '0',
                        'MemWrite': '0',
                        'ALUSrc': '0',
                        'Branch': '0',
                        'Jump': '0',
                        'JumpReg': '0'
                    }
                )
                self.log(f"ID: Branch taken to address {self.pc}")

    def run_cycle(self):
        self.log(f"\n=== Cycle {self.cycle} ===")

        # Write Back stage
        self.write_back()
        self.log(f"Cycle {self.cycle} - WB: Write Back tamamlandı.")

        # Memory Access stage
        self.memory_access()
        self.log(f"Cycle {self.cycle} - MEM: Memory Access tamamlandı.")

        # Execute stage
        self.execute()
        self.log(f"Cycle {self.cycle} - EX: Execute tamamlandı.")

        # Decode stage
        self.decode()
        self.log(f"Cycle {self.cycle} - ID: Decode tamamlandı.")

        # Fetch stage
        self.fetch()
        self.log(f"Cycle {self.cycle} - IF: Fetch tamamlandı.")

        # Increment cycle
        self.cycle += 1

        # Callback to update GUI
        if self.update_callback:
            self.update_callback()

    def is_pipeline_empty(self):
        return all([
            not self.IF_ID.instruction,
            not self.ID_EX.instruction,
            not self.EX_MEM.instruction,
            not self.MEM_WB.instruction,
            self.halted
        ])

    def run(self, max_cycles=100):
        while not self.is_pipeline_empty() and self.cycle < max_cycles:
            self.run_cycle()
            # Uncomment the following line to add a delay between cycles
            # import time
            # time.sleep(1)

# -------------------------------
# Encode Instruction Fonksiyonu
# -------------------------------

def encode_instruction(instr_str: str) -> int:
    # Bu, test programı için çok basit bir kodlayıcıdır.
    # decode_instruction fonksiyonu ile eşleşmelidir.
    parts = instr_str.replace(',', '').split()
    if not parts:
        return (0xF << 12)  # NOP

    opcode = parts[0].lower()  # Case-insensitive

    opcode_map = {
        'add': 0x0,
        'sub': 0x1,
        'and': 0x2,
        'or': 0x3,
        'slt': 0x4,
        'sll': 0x5,
        'srl': 0x6,
        'addi': 0x7,
        'lw': 0x8,
        'sw': 0x9,
        'beq': 0xA,
        'bne': 0xB,
        'j': 0xC,
        'jal': 0xD,
        'jr': 0xE,
        'nop': 0xF
    }

    opcode_val = opcode_map.get(opcode, 0xF)  # Varsayılan NOP

    if opcode in ['add', 'sub', 'and', 'or', 'slt']:
        if len(parts) < 4:
            raise ValueError(f"Geçersiz komut formatı: {instr_str}")
        rd = int(parts[1][1:])  # 'R1' -> 1
        rs = int(parts[2][1:])  # 'R0' -> 0
        rt = int(parts[3][1:])  # 'R0' -> 0
        instr = (opcode_val << 12) | (rd << 9) | (rs << 6) | (rt << 3)
    elif opcode in ['sll', 'srl']:
        if len(parts) < 4:
            raise ValueError(f"Geçersiz komut formatı: {instr_str}")
        rd = int(parts[1][1:])
        rt = int(parts[2][1:])
        shamt = int(parts[3])
        if shamt < 0 or shamt > 7:
            raise ValueError(f"Shift amount out of range (0-7): {shamt} in {instr_str}")
        instr = (opcode_val << 12) | (rd << 9) | (rt << 6) | (shamt << 3)
    elif opcode in ['addi', 'beq', 'bne']:
        if len(parts) < 4:
            raise ValueError(f"Geçersiz komut formatı: {instr_str}")
        rt = int(parts[1][1:])
        rs = int(parts[2][1:])
        imm = int(parts[3])
        if imm < -32 or imm > 31:
            raise ValueError(f"Immediate value out of range (-32 to 31): {imm} in {instr_str}")
        imm &= 0x3F  # 6 bit
        instr = (opcode_val << 12) | (rt << 9) | (rs << 6) | imm
    elif opcode in ['lw', 'sw']:
        if len(parts) < 3:
            raise ValueError(f"Geçersiz komut formatı: {instr_str}")
        rt = int(parts[1][1:])
        # parts[2] 'offset(rs)' formatında
        offset_rs = parts[2]
        try:
            imm_str, rs_str = offset_rs.split('(')
            rs_str = rs_str.rstrip(')')
            rs = int(rs_str[1:])  # 'R0' -> 0
            imm = int(imm_str)
        except:
            raise ValueError(f"Geçersiz bellek adres formatı: {instr_str}")
        if imm < -32 or imm > 31:
            raise ValueError(f"Immediate value out of range (-32 to 31): {imm} in {instr_str}")
        imm &= 0x3F  # 6 bit
        instr = (opcode_val << 12) | (rt << 9) | (rs << 6) | imm
    elif opcode in ['j', 'jal']:
        if len(parts) < 2:
            raise ValueError(f"Geçersiz komut formatı: {instr_str}")
        address = int(parts[1])
        if address < 0 or address > 0x0FFF:
            raise ValueError(f"Address out of range (0-4095): {address} in {instr_str}")
        instr = (opcode_val << 12) | address
    elif opcode == 'jr':
        if len(parts) < 2:
            raise ValueError(f"Geçersiz komut formatı: {instr_str}")
        rs = int(parts[1][1:])
        instr = (opcode_val << 12) | (rs << 9)
    elif opcode == 'nop':
        instr = (0xF << 12)
    else:
        instr = (0xF << 12)  # Varsayılan olarak NOP

    self_log = f"Encoded '{instr_str}' to {instr:04X}"
    print(self_log)
    return instr

# -------------------------------
# Tkinter GUI Sınıfı
# -------------------------------

class ProcessorGUI:
    def __init__(self, root, processor: Processor):
        self.processor = processor
        self.processor.set_update_callback(self.update_gui)

        self.root = root
        self.root.title("16-bit RISC Processor Simulation")
        self.root.geometry("1400x900")  # Daha geniş bir pencere boyutu belirledik

        # ---------------------------
        # Üst Çerçeveler (PC, Register File, Instruction Memory)
        # ---------------------------
        self.top_frame = ttk.Frame(root)
        self.top_frame.pack(fill='x', padx=10, pady=5)

        # Program Counter Panel
        self.pc_frame = ttk.LabelFrame(self.top_frame, text="Program Counter (PC)", width=200)
        self.pc_frame.pack(side='left', fill='both', expand=True, padx=5, pady=5)

        self.pc_var = tk.StringVar(value="0")
        self.pc_label = ttk.Label(self.pc_frame, textvariable=self.pc_var, font=("Helvetica", 14))
        self.pc_label.pack(padx=10, pady=10)

        # Register File Panel
        self.register_frame = ttk.LabelFrame(self.top_frame, text="Register File", width=300)
        self.register_frame.pack(side='left', fill='both', expand=True, padx=5, pady=5)

        self.register_vars = [tk.StringVar(value="0") for _ in range(8)]
        for i in range(8):
            ttk.Label(self.register_frame, text=f"R{i}:").grid(row=i, column=0, sticky="w", padx=5, pady=2)
            ttk.Label(self.register_frame, textvariable=self.register_vars[i]).grid(row=i, column=1, sticky="w", padx=5, pady=2)

        # Instruction Memory Panel
        self.instr_mem_frame = ttk.LabelFrame(self.top_frame, text="Instruction Memory", width=400)
        self.instr_mem_frame.pack(side='left', fill='both', expand=True, padx=5, pady=5)

        self.instr_mem_text = scrolledtext.ScrolledText(self.instr_mem_frame, height=15, width=40, state='disabled')
        self.instr_mem_text.pack(fill='both', expand=True, padx=5, pady=5)

        # ---------------------------
        # Orta Çerçeveler (Pipeline Stages, Control Signals)
        # ---------------------------
        self.middle_frame = ttk.Frame(root)
        self.middle_frame.pack(fill='x', padx=10, pady=5)

        # Pipeline Stages Panel
        self.pipeline_frame = ttk.LabelFrame(self.middle_frame, text="Pipeline Stages", width=400)
        self.pipeline_frame.pack(side='left', fill='both', expand=True, padx=5, pady=5)

        self.pipeline_stages = ["IF/ID", "ID/EX", "EX/MEM", "MEM/WB"]
        self.pipeline_vars = {stage: tk.StringVar(value="NOP") for stage in self.pipeline_stages}
        for idx, stage in enumerate(self.pipeline_stages):
            ttk.Label(self.pipeline_frame, text=f"{stage}:").grid(row=idx, column=0, sticky="w", padx=5, pady=2)
            ttk.Label(self.pipeline_frame, textvariable=self.pipeline_vars[stage], width=40).grid(row=idx, column=1, sticky="w", padx=5, pady=2)

        # Control Signals Panel
        self.control_signals_frame = ttk.LabelFrame(self.middle_frame, text="Control Signals", width=300)
        self.control_signals_frame.pack(side='left', fill='both', expand=True, padx=5, pady=5)

        # Basit bir örnek için bazı kontrol sinyalleri ekliyoruz
        self.control_signals = ["RegWrite", "MemRead", "MemWrite", "ALUSrc", "Branch", "Jump", "JumpReg"]
        self.control_signal_vars = {signal: tk.StringVar(value="0") for signal in self.control_signals}
        for idx, signal in enumerate(self.control_signals):
            ttk.Label(self.control_signals_frame, text=f"{signal}:").grid(row=idx, column=0, sticky="w", padx=5, pady=2)
            ttk.Label(self.control_signals_frame, textvariable=self.control_signal_vars[signal]).grid(row=idx, column=1, sticky="w", padx=5, pady=2)

        # ---------------------------
        # Alt Çerçeveler (Data Memory, Simulation Log, Assembly Input)
        # ---------------------------
        self.bottom_frame = ttk.Frame(root)
        self.bottom_frame.pack(fill='both', expand=True, padx=10, pady=5)

        # Data Memory Panel
        self.memory_frame = ttk.LabelFrame(self.bottom_frame, text="Data Memory (Non-zero Locations)", width=400)
        self.memory_frame.pack(side='left', fill='both', expand=True, padx=5, pady=5)

        self.memory_text = scrolledtext.ScrolledText(self.memory_frame, height=10, width=60, state='disabled')
        self.memory_text.pack(fill='both', expand=True, padx=5, pady=5)

        # Simulation Log Panel
        self.log_frame = ttk.LabelFrame(self.bottom_frame, text="Simulation Log", width=500)
        self.log_frame.pack(side='left', fill='both', expand=True, padx=5, pady=5)

        self.log_text = scrolledtext.ScrolledText(self.log_frame, height=10, width=80, state='disabled')
        self.log_text.pack(fill='both', expand=True, padx=5, pady=5)

        # ---------------------------
        # Assembly Program Input Panel
        # ---------------------------
        self.asm_input_frame = ttk.LabelFrame(root, text="Assembly Program Input", width=600)
        self.asm_input_frame.pack(fill='both', expand=True, padx=10, pady=5)

        self.asm_input_text = scrolledtext.ScrolledText(self.asm_input_frame, height=10, width=100)
        self.asm_input_text.pack(fill='both', expand=True, padx=5, pady=5)

        # ---------------------------
        # Control Buttons
        # ---------------------------
        self.control_buttons_frame = ttk.Frame(root)
        self.control_buttons_frame.pack(fill='x', padx=10, pady=10)

        self.load_button = ttk.Button(self.control_buttons_frame, text="Programı Yükle", command=self.load_program)
        self.load_button.pack(side='left', padx=5, pady=5)

        self.step_button = ttk.Button(self.control_buttons_frame, text="Adım At", command=self.step_cycle)
        self.step_button.pack(side='left', padx=5, pady=5)

        self.run_button = ttk.Button(self.control_buttons_frame, text="Çalıştır", command=self.run_simulation)
        self.run_button.pack(side='left', padx=5, pady=5)

        self.reset_button = ttk.Button(self.control_buttons_frame, text="Reset", command=self.reset_simulation)
        self.reset_button.pack(side='left', padx=5, pady=5)

    def update_gui(self):
        # Update Program Counter
        self.pc_var.set(str(self.processor.pc))

        # Update Registers
        for i in range(8):
            self.register_vars[i].set(str(self.processor.register_file.registers[i]))

        # Update Instruction Memory
        self.instr_mem_text.config(state='normal')
        self.instr_mem_text.delete(1.0, tk.END)
        for addr in range(0, self.processor.program_size, 2):
            try:
                instr_word = self.processor.instruction_memory.load_word(addr)
                # `log=False` ile çağırın
                instr = self.processor.decode_instruction(instr_word, log=False)
                self.instr_mem_text.insert(tk.END, f"Address {addr}: {instr}\n")
                print(f"Instruction Memory Update: Address {addr} -> {instr}")
            except Exception as e:
                self.instr_mem_text.insert(tk.END, f"Address {addr}: Error loading instruction\n")
                print(f"Instruction Memory Error at Address {addr}: {e}")
        self.instr_mem_text.config(state='disabled')

        # Update Pipeline Stages
        if self.processor.IF_ID.instruction:
            self.pipeline_vars["IF/ID"].set(str(self.processor.IF_ID.instruction))
        else:
            self.pipeline_vars["IF/ID"].set("NOP")

        if self.processor.ID_EX.instruction:
            self.pipeline_vars["ID/EX"].set(str(self.processor.ID_EX.instruction))
        else:
            self.pipeline_vars["ID/EX"].set("NOP")

        if self.processor.EX_MEM.instruction:
            self.pipeline_vars["EX/MEM"].set(str(self.processor.EX_MEM.instruction))
        else:
            self.pipeline_vars["EX/MEM"].set("NOP")

        if self.processor.MEM_WB.instruction:
            self.pipeline_vars["MEM/WB"].set(str(self.processor.MEM_WB.instruction))
        else:
            self.pipeline_vars["MEM/WB"].set("NOP")

        # Update Control Signals
        current_instr = self.processor.ID_EX.instruction
        if current_instr and self.processor.ID_EX.control_signals:
            self.control_signal_vars["RegWrite"].set(self.processor.ID_EX.control_signals.get("RegWrite", "0"))
            self.control_signal_vars["MemRead"].set(self.processor.ID_EX.control_signals.get("MemRead", "0"))
            self.control_signal_vars["MemWrite"].set(self.processor.ID_EX.control_signals.get("MemWrite", "0"))
            self.control_signal_vars["ALUSrc"].set(self.processor.ID_EX.control_signals.get("ALUSrc", "0"))
            self.control_signal_vars["Branch"].set(self.processor.ID_EX.control_signals.get("Branch", "0"))
            self.control_signal_vars["Jump"].set(self.processor.ID_EX.control_signals.get("Jump", "0"))
            self.control_signal_vars["JumpReg"].set(self.processor.ID_EX.control_signals.get("JumpReg", "0"))
        else:
            for signal in self.control_signals:
                self.control_signal_vars[signal].set("0")

        # Update Data Memory
        self.memory_text.config(state='normal')
        self.memory_text.delete(1.0, tk.END)
        
        # Belirli bir adresi kontrol etmek için (Örneğin, adres 30)
        addr = 30
        try:
            word = self.processor.data_memory.load_word(addr)
            if word != 0:
                self.memory_text.insert(tk.END, f"Address {addr}: {word}\n")
                print(f"Data Memory at Address {addr}: {word}")
        except Exception as e:
            self.memory_text.insert(tk.END, f"Address {addr}: Error loading word\n")
            print(f"Memory Access Error at Address {addr}: {e}")
        
        # Diğer non-zero adresleri göstermek için devam edebilirsiniz
        for addr in range(0, len(self.processor.data_memory.memory), 2):
            word = self.processor.data_memory.load_word(addr)
            if word != 0 and addr != 30:
                self.memory_text.insert(tk.END, f"Address {addr}: {word}\n")
        self.memory_text.config(state='disabled')

        # Update Simulation Log
        self.log_text.config(state='normal')
        # Yeni eklenen log mesajlarını ekle
        while self.processor.logs:
            message = self.processor.logs.pop(0)
            self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')

    def load_program(self):
        asm_code = self.asm_input_text.get("1.0", tk.END).strip()
        if not asm_code:
            messagebox.showwarning("Uyarı", "Lütfen yüklemek için assembly kodu girin.")
            return

        asm_lines = asm_code.splitlines()
        encoded_program = []
        try:
            for line in asm_lines:
                line = line.strip()
                if not line or line.startswith('#'):  # Yorumları atla
                    continue
                encoded = encode_instruction(line)
                encoded_program.append(encoded)
                print(f"Encoded Instruction: {encoded:04X}")  # Eklenen satır
        except ValueError as ve:
            messagebox.showerror("Hata", f"Assembly kodu hatası: {ve}")
            return

        self.processor.load_program(encoded_program)
        self.processor.cycle = 0
        self.processor.halted = False
        self.update_gui()
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.insert(tk.END, "Program başarıyla yüklendi.\n")
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')
        print("Program başarıyla yüklendi.")

    def step_cycle(self):
        if not self.processor.halted and self.processor.cycle < 100:
            try:
                self.processor.run_cycle()
            except Exception as e:
                messagebox.showerror("Hata", f"Simülasyon sırasında hata oluştu:\n{e}")
                print(f"Simülasyon Hatası: {e}")
        else:
            self.log_text.config(state='normal')
            self.log_text.insert(tk.END, "Simülasyon tamamlandı veya maksimum döngü sayısına ulaşıldı.\n")
            self.log_text.see(tk.END)
            self.log_text.config(state='disabled')

    def run_simulation(self):
        if not self.processor.halted and self.processor.cycle < 100:
            try:
                self.processor.run_cycle()
                self.root.after(500, self.run_simulation)  # 500ms sonra tekrar çalıştır
            except Exception as e:
                messagebox.showerror("Hata", f"Simülasyon sırasında hata oluştu:\n{e}")
                print(f"Simülasyon Hatası: {e}")
        else:
            self.log_text.config(state='normal')
            self.log_text.insert(tk.END, "Simülasyon tamamlandı veya maksimum döngü sayısına ulaşıldı.\n")
            self.log_text.see(tk.END)
            self.log_text.config(state='disabled')

    def reset_simulation(self):
        self.processor = Processor()
        self.processor.set_update_callback(self.update_gui)
        self.processor.cycle = 0
        self.processor.halted = False
        self.update_gui()
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.insert(tk.END, "Simülasyon sıfırlandı.\n")
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')
        print("Simülasyon sıfırlandı.")

# -------------------------------
# Ana Fonksiyon ve GUI Başlatma
# -------------------------------

def main():
    root = tk.Tk()
    processor = Processor()
    gui = ProcessorGUI(root, processor)
    gui.update_gui()
    root.mainloop()

if __name__ == "__main__":
    main()
