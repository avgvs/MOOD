# MOOD

`MOOD (Mimetically Orchestrated Operational Dialect)` is a stack-based esoteric language where programs are built ONLY from two-character ASCII emoticon tokens and the facial expressions conveyed by the emoticons are intended to mimic the operation their tokens perform inside the program.

`MOOD` is designed to be an intuitive, playful language for learning and exploring programming and computational concepts such as `operators` & `precedence`, the difference between `strings` and `ints`, the concept of `variables` & `binding`, `parsing`, as well as more adept concepts such as `inline`, `tokenization`, `stacks`, etc.

This project is still in development and will most likely stay open for improvement indefinitely. If you find this project interesting, feel free fork it, moodify (sorry), and contribute however you wish. Help is always appreciated.

## Current implementation

The language is built around a simple Python interpreter that reads and tokenizes sequences of paired characters. To start a program in MOOD, simple run the interpreter and write the tokens directly on the terminal OR run a source file already containing the desired tokens.

## Run

```bash
python mood.py
```

To run a source file:

```bash
python mood.py program.mood
```

## License

This project is released under the MIT License — see `LICENSE` for details.

## Concepts

MOOD is intentionally simple, but exposes a number of foundational programming and language-design concepts:

- **Stacks:** stack-based evaluation, push/pop semantics, and why stack machines model computation simply.
- **Tokenization & Parsing:** how paired-character tokens are recognized and turned into operations.
- **Execution Modes:** difference between text-mode and exec-mode, including inline execution behavior.
- **Operators & Precedence:** how operator ordering and implicit grouping affect results.
- **Control Flow:** loops, conditionals, checkpoints, and simple flow control constructs.
- **Variables & Binding:** naming, assignment, multi-part identifiers, and lookup semantics.
- **Data Types:** strings vs integers and simple conversion rules.
- **Randomness & Nondeterminism:** range-based random values and testing considerations.
- **Interpreter Engineering:** building an evaluator, REPL behavior, testing, and embedding in other tools.

## Documentation

Check the [documentation](https://github.com/avgvs/MOOD/blob/main/DOCUMENTATION.md) for the technical specifications and for the complete set of tokens available in MOOD.

## Examples

:O:>:>
```
b
```

:O:<:<:<
```
3
```

:O:D:D:D:D:D:D:D:D:|:>:>:>:>:>:|:>:>:>:>:>:>:>:>:>:>:>:>:|:>:>:>:>:>:>:>:>:>:>:>:>:|:>:>:>:>:>:>:>:>:>:>:>:>:>:>:>
```
Hello
```

:O:>:|:>:>:|:>:>:>:P:|:<:|:<:<:|:<:<:<
```
abc 123
```

:O;):<:<:):<:<:]:<:<:< ----- (2+2x3)
```
8
```

:O:<:<:):<:<:]:<:<:< ----- (same as above but with no execution)
```
2+2x3
```

:O;):<:<:):<:<:x:O;):<:<:]:<:<:x ----- (2 + 2 | 2 x 2)
```
4 (two times)
```

:<:<:|:>:> ----- (2b)
```
N/A (Nothing was printed. Saved in stack only.)
```

:O;):<:<:<:<:<:<:<:<:<:<:<:<:):<:<:<:<:#:> ----- (12 + 4 and 'a')
```
16a
```

:O;):<:<:<:<:<:<:<:<:<:<:<:<:]:{:<:<:<:<:):<:<:<:<:<:<:<:<:[:<:<:<:<:<:<:<:<:< ----- (12 x √4 + 8 / 9)
```
24
```

;):>c::<:<:<:>:>c::v:>:O:v:>:> ----- (a = 3, b = a. Print 'b')
```
3
```

;):>:>:>:|:>c::>:>:|:>:O:v:>:>:>:|:> ----- (ca = ba. Print 'ca')

```
ba 
```
:>:>:>:|:>c::<:<:<:>:>:|:>c::<:<:x:O:>:>:>:|:>:|:>:>:P;):v:>:>:>:|:>:):v:>:>:|:>:x ----- (ca = 3, ba = 2. Print the word "cab" and the result of "ca" + "ba")
```
cab 5
```

;):>c::<:>:>c::<:<:/:v:>:>o::v:>:v:>:>:>c::D:D:D:|:>:|:>:>:>:>:>:>:>:>:>:>:>:>:>:>:>:>:>:>:>:>:\\:v:>:>:>c::<:<:<:<:O:v:>:>:> ----- (a = 1, b = 2, if b > a, c = "Cat", else c = 4. Print 'c')
```
Cat
```

:O;):s:<:):<:<:<:<:<
```
[random number between 0 and 5]
```

## TODO

- Harshen syntax rules and logical validation rules. Example: Assigning a value to a string does not require any symbol to be written beforehand, only reading it does. This could pose problems once the language becames more robust and/or when longer sequences/stacks are written.
- Expand logical capabilities (such as bindind values and memory persistence)
- Further understand and develop stack-logic to make use of following programs more optimal
- Test programs with more complex and longer logic
- Define how zeros work in ranges and whether they should be a different character/mechanic or not
- Fix random number logic (currently not defining the ranges correctly)
- Develop decimal capabilities and more punctuations (if viable)
