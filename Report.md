Eray Gümüşbaş 212010020094
Hüseyin Emre Duman 212010020041
Esra Nil Doğan 222010020053
Nesibe Nilay Coşar 212010020057

# 16-bit RISC Processor Simulation Report

## Introduction

This report presents the design, implementation, and evaluation of a 16-bit Reduced Instruction Set Computer (RISC) processor simulator. The project combines the theoretical principles of computer architecture with practical simulation techniques, providing a detailed view of the internal workings of a RISC processor. The simulator includes a pipeline structure, hazard handling, and a graphical user interface (GUI) for enhanced interactivity and visualization.

## Objectives

The primary objectives of the project are as follows:

1. Develop a functional simulation of a 16-bit RISC processor.
2. Implement a 5-stage pipeline architecture to simulate instruction execution.
3. Handle pipeline hazards, including data and control hazards, effectively.
4. Create an interactive GUI for user input, state visualization, and debugging.
5. Provide a platform to load and execute custom assembly programs.

## System Architecture

### Processor Design

The processor is built around a 16-bit instruction set with the following stages:

1. **Instruction Fetch (IF)**: Reads instructions from memory.
2. **Instruction Decode (ID)**: Decodes the instruction and generates control signals.
3. **Execute (EX)**: Performs arithmetic and logic operations.
4. **Memory Access (MEM)**: Handles data memory read/write operations.
5. **Write Back (WB)**: Writes results back to the register file.

### Pipeline Registers

The pipeline architecture uses the following registers to store intermediate results and control signals:

- `IF_ID`: Connects the Fetch and Decode stages.
- `ID_EX`: Connects the Decode and Execute stages.
- `EX_MEM`: Connects the Execute and Memory stages.
- `MEM_WB`: Connects the Memory and Write Back stages.

### Hazard Detection and Forwarding

1. **Hazard Detection Unit**: Identifies data hazards and implements stalling when necessary.
2. **Forwarding Unit**: Resolves hazards by forwarding results between pipeline stages.

### Control Unit

The Control Unit generates control signals based on the opcode of the instruction. These signals drive operations in each pipeline stage.

## Implementation

### Programming Language and Libraries

The simulation is implemented in Python, leveraging the following libraries:

- **Tkinter**: For GUI development.
- **Dataclasses**: For defining instruction and pipeline register structures.

### Key Classes

1. **Instruction**: Represents a single instruction with fields for opcode, registers, and immediate values.
2. **RegisterFile**: Simulates general-purpose registers R0 to R7.
3. **Memory**: Handles both instruction and data memory.
4. **Processor**: Simulates the overall processor pipeline and control flow.
5. **ProcessorGUI**: Provides an interactive GUI for the simulator.

## Results

### Functional Validation

The processor simulator was tested with a variety of assembly programs, including:

1. Arithmetic operations:
   ```assembly
   add R1, R2, R3
   sub R4, R1, R5
   ```
2. Memory operations:
   ```assembly
   lw R6, 0(R2)
   sw R6, 4(R2)
   ```
3. Branching and jumping:
   ```assembly
   beq R1, R4, -2
   j 12
   ```

### Performance Metrics

- **Pipeline Efficiency**: The 5-stage pipeline processes multiple instructions concurrently, demonstrating improved throughput.
- **Hazard Resolution**: Data hazards are effectively resolved using forwarding and stalling mechanisms.

### User Interaction

The GUI provides an intuitive interface to:

- Load assembly programs.
- View pipeline stages in real-time.
- Monitor register and memory states.
- Analyze simulation logs for debugging.

## Discussion

### Strengths

1. Comprehensive pipeline simulation with hazard handling.
2. Intuitive GUI for enhanced user experience.
3. Flexible assembly program input for diverse test scenarios.

### Limitations

1. Immediate value range is restricted to -32 to 31.
2. Fixed memory and register sizes.
3. Limited instruction set compared to modern architectures.

### Future Work

1. Extend the instruction set to include more operations.
2. Implement dynamic branch prediction for better control hazard handling.
3. Support for floating-point operations.
4. Add performance monitoring tools for cycle-by-cycle analysis.

## Conclusion

The 16-bit RISC processor simulation successfully demonstrates the core principles of pipeline architecture, hazard resolution, and control signal generation. The project provides a solid foundation for further exploration and development in computer architecture simulation.

