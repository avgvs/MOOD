# MOOD Language Guide

This guide documents the current behavior of the MOOD interpreter in this workspace. It focuses on how tokens work, how modes interact, and how execution blocks behave inline with text as the program is written.

## 1. Tokenization

- MOOD programs are strictly 2-character tokens.
- The source must contain an even number of characters.
- Unknown tokens raise an error at runtime.

## 2. Modes and Block Flow

MOOD has two modes: text mode and execution mode. A program is processed left to right, and blocks are flushed when they end.

### 2.1 Text Mode (default)

Text mode builds a text buffer. When the block ends, the buffer is pushed onto the stack. If `:O` was seen, the buffer is printed at flush time.

Common text tokens:

- `:>`: lowercase letter (by run length)
- `:D`: uppercase letter (by run length)
- `:<`: number (by run length)
- `:P`: space
- `:|`: separator (no output in text mode)
- `:v`: read variable name and output its value (if defined); otherwise outputs the name itself

Block control:

- `;)`: switch to execution mode
- `:x`: flush the current block
- `:O`: mark the current block to print when it flushes

### 2.2 Execution Mode

Execution mode collects tokens into an execution parts list. The block is evaluated on `:x` or end of file.

The evaluation result is:

- pushed to the stack for normal execution blocks
- appended to the current text buffer for inline execution blocks

Observation: `:x` is not obligatory for execution or block delimitation, but it helps for isolating logic in long programs. 

### 2.3 Inline Execution

If `;)` appears after some text has already been buffered, the execution block becomes inline. This makes the block act like an inline expression inside a sentence.

Rules:

- Inline exec results are appended to the current text buffer.
- `:O` inside an inline exec defers printing until the text block flushes.
- `:x` ends the exec block and returns to text mode.

Observation: Mathematical operation use the standard `Infix` notation.

## 3. Value Tokens and Identifiers

### 3.1 Value Tokens

Runs of these tokens are turned into values:

- `:>`: lowercase letter, `1 -> a`, `2 -> b`, ..., `26 -> z` (wraps)
- `:D`: uppercase letter, `1 -> A`, `2 -> B`, ..., `26 -> Z` (wraps)
- `:<`: number, run length as a decimal integer

Example:

- `:>:>:>` -> `c`
- `:<:<:<` -> `3`

### 3.2 Multi-character Identifiers

Variables can have multi-character names. The identifier is built from sequences of `:<`, `:>`, `:D`, with optional `:|` separators.

Example:

- `:>:>:>:|:>` -> `ca`
- `:>:>:|:<:<` -> `b2`

## 4. Variables

### 4.1 Read (`:v`)

- In text mode, `:v` reads a name and outputs its value if it exists, otherwise it outputs the name itself.
- In exec mode, `:v` reads a name and produces a variable reference. If the variable is not defined, execution fails with an error.

### 4.2 Assignment (`c:`)

Assignment only works in execution mode.

- The left side is the variable name.
- The right side is an expression.
- The variable name can be a multi-token identifier.

Example:

- `;):>:>:>:|:>c::<:<:<:x` assigns `ca = 3`

## 5. Operators (Execution Mode)

Arithmetic:

- `:)` add
- `:(` subtract
- `:]` multiply
- `:[` divide
- `:}` exponent
- `:{` square root (integer)

Comparison:

- `C:` equals
- `:c` not equal
- `:C` strict not equal (value or type)
- `o:` greater than
- `:o` less than

Control:

- `:/` if
- `:\` else
- `:T` loop
- `:s` random
- `:X` clear stack

## 6. Execution Separators (`:#` and `:|`)

Inside execution mode, `:#` and `:|` can split the execution parts into a left and right side. Each side is evaluated and their string results are concatenated.

This is useful for joining text and numeric results without forcing arithmetic.

## 7. Evaluation Rules (Exec Mode)

- If an execution part list has no operators, its atoms are joined as text.
- Arithmetic operators only accept numeric operands.
- If you need to mix text and numbers, use `:#` or `:|` to join results.

## 8. Examples

Inline execution appended to text:

```
:O:>:>:>:|:>:|:>:>:P;):<:<:):<:<:x
```

Output:

```
cab 4
```

Assignments in exec, then inline output:

```
;):>:>:>:|:>c::<:<:<:>:>:|:>c::<:<:x:O:>:>:>:|:>:|:>:>:P;):v:>:>:>:|:>:):v:>:>:|:>:x
```

Output:

```
cab 5
```

## 9. Unimplemented or Reserved Tokens

The following tokens are listed here but are not yet implemented in the interpreter:

- `:B`, `D:`, `:^`, `:Y`, `:3`, `:*`, `:@`, `:b`

These may be added later or redefined. I'm still thinking if they will be used at all and what they should serve for.