# 16-bit RISC Processor Simulation

## Overview

This project implements a simulation of a 16-bit Reduced Instruction Set Computer (RISC) processor. The processor supports a pipeline architecture with basic hazard detection, forwarding, and a graphical user interface (GUI) built using Python's Tkinter library.

## Features

- **16-bit Instruction Set**: Implements a custom instruction set with basic arithmetic, logic, memory, and branch operations.
- **Pipeline Architecture**: Simulates a 5-stage pipeline (Fetch, Decode, Execute, Memory, Write Back) with hazard detection and forwarding mechanisms.
- **Hazard Detection**: Includes detection and resolution of data hazards using stalling and forwarding.
- **GUI Interface**: Visual representation of the processor's state, including registers, memory, pipeline stages, and control signals.
- **Control Signals**: Displays control signals for each instruction at different pipeline stages.
- **Simulation Log**: Detailed log of each cycle’s activity, aiding debugging and analysis.
- **Assembly Program Input**: Allows users to input custom assembly programs for simulation.

---

## Project Structure

### Classes and Functions

### 1. **Instruction**

A dataclass representing a single instruction. Supports encoding and decoding of instructions.

### 2. **RegisterFile**

Manages the processor's general-purpose registers (R0 to R7).

### 3. **Memory**

Handles byte-addressable memory operations for instruction and data memory.

### 4. **ControlUnit**

Generates control signals based on the opcode of an instruction.

### 5. **Pipeline Registers**

Classes for pipeline registers:

- `IF_ID`
- `ID_EX`
- `EX_MEM`
- `MEM_WB`

### 6. **HazardDetectionUnit**

Detects data hazards and implements stalling.

### 7. **ForwardingUnit**

Handles forwarding to resolve data hazards.

### 8. **Processor**

Simulates the 16-bit RISC processor, including pipeline stages, hazard detection, and memory operations.

### 9. **ProcessorGUI**

Provides a Tkinter-based GUI for interacting with and visualizing the processor’s state.

### 10. **encode\_instruction**

Encodes assembly instructions into 16-bit binary format for simulation.

---

## Usage

### Installation

1. Ensure Python 3.x is installed on your system.
2. Install required libraries:
   ```
   pip install tk
   ```

### Running the Simulation

1. Save the script to a file, e.g., `risc_processor.py`.
2. Run the script:
   ```
   python risc_processor.py
   ```
3. The GUI will open, allowing you to:
   - Load assembly programs.
   - Step through simulation cycles.
   - View the processor's state.

### GUI Components

- **Program Counter (PC)**: Displays the current instruction address.
- **Register File**: Shows the values of registers R0 to R7.
- **Instruction Memory**: Displays loaded instructions.
- **Pipeline Stages**: Shows instructions in each pipeline stage.
- **Control Signals**: Displays control signals for the current instruction.
- **Data Memory**: Shows non-zero memory locations.
- **Simulation Log**: Logs each cycle's operations.
- **Assembly Input**: Allows users to input assembly code.

### Controls

- **Programı Yükle**: Loads and encodes the assembly program.
- **Adım At**: Steps through one cycle of the simulation.
- **Çalıştır**: Runs the simulation continuously.
- **Reset**: Resets the processor and pipeline state.

---

## Example Assembly Program

```assembly
add R1, R2, R3
sub R4, R1, R5
lw R6, 0(R2)
sw R6, 4(R2)
beq R1, R4, -2
j 12
```

This program demonstrates arithmetic operations, memory access, branching, and jumping.

---

## Notes

1. **Pipeline Hazards**:

   - Data hazards are resolved using stalling and forwarding.
   - Control hazards are partially resolved by inserting NOPs after branches.

2. **Instruction Format**:

   - Encodes instructions as 16-bit binary values.
   - Assembly instructions must match the defined format.

3. **Limitations**:

   - Immediate values are restricted to -32 to 31.
   - Memory and register sizes are fixed.
   - Simulation cycles are limited to 100 by default.

---

## Future Improvements

- Support for floating-point operations.
- Dynamic pipeline depth configuration.
- Enhanced branch prediction mechanisms.
- Support for more complex assembly programs.

---