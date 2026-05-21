#!/usr/bin/env python3
"""MOOD v0.7.1 interpreter.

Semantics implemented here:
- Strict 2-character tokens.
- Text mode by default.
- `;)` enters execution mode.
- `:x` ends the current block / returns to text mode.
- `:0` marks the current block for printing.
- Text mode constructs strings from repeated tokens.
- Exec mode uses a stack and performs math operations.
- Unknown tokens are fatal errors.
"""
from __future__ import annotations

import argparse
import math
import random
import sys
from dataclasses import dataclass, field
from typing import List, Sequence


class MoodError(RuntimeError):
    pass


@dataclass
class BlockState:
    mode: str = "text"
    text_buffer: List[str] = field(default_factory=list)
    exec_parts: List[object] = field(default_factory=list)
    print_pending: bool = False
    inline_exec: bool = False
    print_point: int | None = None


class Interpreter:
    def __init__(self) -> None:
        self.stack: List[object] = []
        self.vars = {}

    @staticmethod
    def tokenize(code: str) -> List[str]:
        if len(code) % 2 != 0:
            raise MoodError("MOOD source must contain an even number of characters.")
        return [code[i : i + 2] for i in range(0, len(code), 2)]

    @staticmethod
    def _pop_num(stack: List[object]) -> float:
        if not stack:
            raise MoodError("Stack underflow")
        value = stack.pop()
        if isinstance(value, (int, float)):
            return value
        if isinstance(value, str):
            try:
                return int(value)
            except ValueError:
                try:
                    return float(value)
                except ValueError as exc:
                    raise MoodError(f"Expected numeric value, got {value!r}") from exc
        raise MoodError(f"Expected numeric value, got {value!r}")

    @staticmethod
    def _count_run(tokens: Sequence[str], start: int, token: str) -> tuple[int, int]:
        count = 0
        index = start
        while index < len(tokens) and tokens[index] == token:
            count += 1
            index += 1
        return count, index

    @staticmethod
    def _lower_letter(count: int) -> str:
        return chr(ord("a") + ((count - 1) % 26))

    @staticmethod
    def _upper_letter(count: int) -> str:
        return chr(ord("A") + ((count - 1) % 26))

    def _read_identifier(self, tokens: Sequence[str], index: int) -> tuple[str, int]:
        if index >= len(tokens):
            raise MoodError("Expected identifier after :v")
        parts: List[str] = []
        i = index
        while i < len(tokens):
            token = tokens[i]
            if token == ":<":
                count, next_index = self._count_run(tokens, i, ":<")
                parts.append(str(count))
                i = next_index
                continue
            if token == ":>":
                count, next_index = self._count_run(tokens, i, ":>")
                parts.append(self._lower_letter(count))
                i = next_index
                continue
            if token == ":D":
                count, next_index = self._count_run(tokens, i, ":D")
                parts.append(self._upper_letter(count))
                i = next_index
                continue
            if token == ":|":
                i += 1
                continue
            break

        if not parts:
            raise MoodError(f"Invalid identifier token {tokens[index]!r} at index {index}")

        return "".join(parts), i

    def _text_value(self, token: str, tokens: Sequence[str], index: int) -> tuple[str, int]:
        if token == ":<":
            count, next_index = self._count_run(tokens, index, ":<")
            return str(count), next_index
        if token == ":>":
            count, next_index = self._count_run(tokens, index, ":>")
            return self._lower_letter(count), next_index
        if token == ":D":
            count, next_index = self._count_run(tokens, index, ":D")
            return self._upper_letter(count), next_index
        if token == ":P":
            return " ", index + 1
        if token == ":|":
            return "", index + 1
        if token == ":v":
            name, next_index = self._read_identifier(tokens, index + 1)
            value = self.vars.get(name, name)
            return str(value), next_index
        return self._text_operator(token), index + 1

    @staticmethod
    def _text_operator(token: str) -> str:
        mapping = {
            ":)": "+",
            ":(": "-",
            ":]": "x",
            ":[": "/",
            ":{": "√",
            ":}": "^",
            "c:": "=",
            "C:": "==",
            ":c": "!=",
            ":C": "!==",
            "o:": ">",
            ":o": "<",
            ":/": "?",
            ":\\": ":",
            ";>": ",",
            ";<": ".",
            ":O": "!",
            ":S": "?",
        }
        if token not in mapping:
            raise MoodError(f"Unknown token in text mode: {token!r}")
        return mapping[token]

    def _exec_step(self, token: str, tokens: Sequence[str], index: int, state: BlockState) -> int:
        if token == ":<":
            count, next_index = self._count_run(tokens, index, ":<")
            state.exec_parts.append(count)
            return next_index
        if token == ":>":
            count, next_index = self._count_run(tokens, index, ":>")
            state.exec_parts.append(self._lower_letter(count))
            return next_index
        if token == ":D":
            count, next_index = self._count_run(tokens, index, ":D")
            state.exec_parts.append(self._upper_letter(count))
            return next_index
        if token == ":P":
            state.exec_parts.append(" ")
            return index + 1
        if token == ":|":
            state.exec_parts.append(":|")
            return index + 1
        if token == ":#":
            state.exec_parts.append(":#")
            return index + 1
        if token == ";>":
            state.exec_parts.append(",")
            return index + 1
        if token == ";<":
            state.exec_parts.append(".")
            return index + 1
        if token == ":O":
            state.exec_parts.append("!")
            return index + 1
        if token == ":S":
            state.exec_parts.append("?")
            return index + 1
        if token == ":B":
            state.exec_parts.append("SEQ")
            return index + 1
        if token == ":X":
            state.exec_parts.append("CLEAR_STACK")
            return index + 1
        if token == ":v":
            name, next_index = self._read_identifier(tokens, index + 1)
            state.exec_parts.append(("var", name))
            return next_index
        if token == ":s":
            state.exec_parts.append("RAND")
            return index + 1
        if token == ":^":
            state.exec_parts.append("CHR")
            return index + 1
        if token == ":T":
            state.exec_parts.append("LOOP")
            return index + 1
        if token == ":)":
            state.exec_parts.append("+")
            return index + 1
        if token == ":(":
            state.exec_parts.append("-")
            return index + 1
        if token == ":]":
            state.exec_parts.append("*")
            return index + 1
        if token == ":[":
            state.exec_parts.append("/")
            return index + 1
        if token == ":{":
            state.exec_parts.append("sqrt")
            return index + 1
        if token == ":}":
            state.exec_parts.append("**")
            return index + 1
        if token == "c:":
            state.exec_parts.append("=")
            return index + 1
        if token == "C:":
            state.exec_parts.append("==")
            return index + 1
        if token == ":c":
            state.exec_parts.append("!=")
            return index + 1
        if token == ":C":
            state.exec_parts.append("!==")
            return index + 1
        if token == "o:":
            state.exec_parts.append(">")
            return index + 1
        if token == ":o":
            state.exec_parts.append("<")
            return index + 1
        if token == ":/":
            state.exec_parts.append("IF")
            return index + 1
        if token == ":\\":
            state.exec_parts.append("ELSE")
            return index + 1
        raise MoodError(f"Unknown token in execution mode: {token!r}")

    def _resolve_value(self, value: object) -> object:
        if isinstance(value, tuple) and len(value) == 2 and value[0] == "var":
            name = value[1]
            if name not in self.vars:
                raise MoodError(f"Unknown variable {name!r}")
            return self.vars[name]


        if isinstance(value, str):
            try:
                return int(value)
            except ValueError:
                try:
                    return float(value)
                except ValueError:
                    return value

        return value

    def _assignment_name(self, parts: Sequence[object], eq_index: int) -> str:
        if eq_index == 0:
            raise MoodError("Assignment missing variable name before c:")

        name_token = parts[eq_index - 1]
        if isinstance(name_token, tuple) and len(name_token) == 2 and name_token[0] == "var":
            return name_token[1]

        operator_tokens = {
            "**",
            "*",
            "/",
            "+",
            "-",
            ">",
            "<",
            "==",
            "!=",
            "!==",
            "IF",
            "ELSE",
            "=",
            "sqrt",
            "RAND",
            "LOOP",
            "CLEAR_STACK",
            "CHR",
            "SEQ",
            ":#",
        }

        name_parts: List[str] = []
        i = eq_index - 1
        while i >= 0:
            part = parts[i]
            if part == ":|":
                i -= 1
                continue
            if isinstance(part, str) and part in operator_tokens:
                break
            if isinstance(part, tuple):
                break
            if isinstance(part, (int, float)):
                name_parts.append(str(part))
                i -= 1
                continue
            if isinstance(part, str):
                name_parts.append(part)
                i -= 1
                continue
            break

        if not name_parts:
            raise MoodError("Assignment variable name must be text")

        return "".join(reversed(name_parts))

    def _evaluate_expr(self, parts: Sequence[object]) -> object:
        if not parts:
            return None

        merged: List[object] = []
        i = 0
        while i < len(parts):
            a = parts[i]
            if i + 2 < len(parts) and parts[i + 1] == ".":
                b = parts[i + 2]
                left_ok = isinstance(a, (int, float)) or (isinstance(a, str) and str(a).isdigit())
                right_ok = isinstance(b, (int, float)) or (isinstance(b, str) and str(b).isdigit())
                if left_ok and right_ok:
                    try:
                        merged.append(float(f"{a}.{b}"))
                        i += 3
                        continue
                    except Exception:
                        pass
            merged.append(a)
            i += 1
        parts = merged

        if parts[0] == "RAND":
            if len(parts) == 1:
                return random.randint(0, 100)
            max_val = self._evaluate_expr(parts[1:])
            if not isinstance(max_val, (int, float)):
                raise MoodError(f"Expected numeric max for RAND, got {max_val!r}")
            m = int(max_val)
            if m <= 0:
                return 0
            return random.randint(0, m - 1)

        if len(parts) == 1:
            return self._resolve_value(parts[0])

        if len(parts) == 2 and parts[0] == "sqrt":
            value = self._resolve_value(parts[1])
            if not isinstance(value, (int, float)):
                raise MoodError(f"Expected numeric value after sqrt, got {value!r}")
            if value < 0:
                raise MoodError("Square root of negative number")
            return math.isqrt(int(value))

        if len(parts) == 2 and parts[0] == "CHR":
            value = self._resolve_value(parts[1])
            if not isinstance(value, (int, float)):
                raise MoodError(f"Expected numeric value after CHR, got {value!r}")
            return chr(int(value) % 256)
        
        expr_operators = {"**", "*", "/", "+", "-", ">", "<", "==", "!=", "!==", "sqrt", "CHR", "RAND", "=", "IF", "ELSE"}
        if len(parts) > 1 and not any(part in expr_operators for part in parts):
            return "".join(str(self._resolve_value(part)) for part in parts)

        precedence = {
            "**": 5,
            "*": 4,
            "/": 4,
            "+": 3,
            "-": 3,
            ">": 2,
            "<": 2,
            "==": 1,
            "!=": 1,
            "!==": 1,
        }
        output: List[object] = []
        operators: List[str] = []

        for part in parts:
            if part == "sqrt":
                operators.append(part)
                continue
            if part == "CHR":
                operators.append(part)
                continue
            if part == "RAND":
                operators.append(part)
                continue
            if part in (":#", ":|"):
                continue

            if part in precedence:
                while operators:
                    top = operators[-1]
                    if top == "sqrt":
                        break
                    if precedence[top] < precedence[part] or (precedence[top] == precedence[part] and part == "**"):
                        break
                    output.append(operators.pop())
                operators.append(part)
                continue

            output.append(self._resolve_value(part))

        while operators:
            output.append(operators.pop())

        value_stack: List[object] = []
        for part in output:
            if part == "sqrt":
                if not value_stack:
                    raise MoodError("Stack underflow")
                value = value_stack.pop()
                if not isinstance(value, (int, float)):
                    raise MoodError(f"Expected numeric value, got {value!r}")
                if value < 0:
                    raise MoodError("Square root of negative number")
                value_stack.append(math.isqrt(int(value)))
                continue

            if part == "CHR":
                if not value_stack:
                    raise MoodError("Stack underflow")
                value = value_stack.pop()
                if not isinstance(value, (int, float)):
                    raise MoodError(f"Expected numeric value, got {value!r}")
                value_stack.append(chr(int(value) % 256))
                continue

            if part == "RAND":
                if not value_stack:
                    value_stack.append(random.randint(0, 100))
                    continue
                max_val = value_stack.pop()
                if not isinstance(max_val, (int, float)):
                    raise MoodError(f"Expected numeric max for RAND, got {max_val!r}")
                m = int(max_val)
                if m <= 0:
                    value_stack.append(0)
                else:
                    value_stack.append(random.randint(0, m - 1))
                continue

            if part in precedence:
                if len(value_stack) < 2:
                    raise MoodError("Stack underflow")
                right = value_stack.pop()
                left = value_stack.pop()
                if not isinstance(left, (int, float)) or not isinstance(right, (int, float)):
                    raise MoodError(f"Expected numeric values, got {left!r} and {right!r}. Use :# to concatenate non-numeric values.")
                if part == "+":
                    value_stack.append(left + right)
                elif part == "-":
                    value_stack.append(left - right)
                elif part == "*":
                    value_stack.append(left * right)
                elif part == "/":
                    if right == 0:
                        raise MoodError("Division by zero")
                    value_stack.append(left / right)
                elif part == "**":
                    value_stack.append(left**right)
                elif part == ">":
                    value_stack.append(left > right)
                elif part == "<":
                    value_stack.append(left < right)
                elif part == "==":
                    value_stack.append(left == right)
                elif part == "!=":
                    value_stack.append(left != right)
                elif part == "!==":
                    value_stack.append((left != right) or (type(left) is not type(right)))
                continue

            value_stack.append(self._resolve_value(part))

        if len(value_stack) != 1:
            raise MoodError(f"Invalid execution block: {parts!r}")
        return value_stack[0]

    def _consume_condition(self, parts: Sequence[object]) -> tuple[bool, int]:
        if not parts:
            raise MoodError("IF missing condition")

        comparison_ops = {">", "<", "==", "!=", "!=="}
        if len(parts) >= 3 and parts[1] in comparison_ops:
            condition = self._evaluate_expr(parts[:3])
            return bool(condition), 3

        if len(parts) >= 3 and parts[1] == "=":
            condition = self._evaluate_exec_parts(parts[:3])
            return bool(condition), 3

        condition = self._evaluate_exec_parts([parts[0]])
        return bool(condition), 1

    def _evaluate_exec_parts(self, parts: Sequence[object]) -> object:
        if not parts:
            return None

        if "CLEAR_STACK" in parts:
            self.stack.clear()
            parts = tuple(p for p in parts if p != "CLEAR_STACK")
            if not parts:
                return None
            
        if len(parts) >= 3 and parts[1] == "LOOP":
            count_val = self._resolve_value(parts[0])
            if not isinstance(count_val, (int, float)):
                raise MoodError(f"Loop count must be numeric, got {count_val!r}")
            count = int(count_val)
            body = parts[2:]
            last = None
            for _ in range(max(0, count)):
                last = self._evaluate_exec_parts(body)
                if last is not None:
                    self.stack.append(last)
            return last

        if "IF" in parts:
            if_index = parts.index("IF")
            pre_if_parts = parts[:if_index]

            setup_before_if = "=" in pre_if_parts

            if setup_before_if:
                self._evaluate_exec_parts(pre_if_parts)
            elif if_index == 0:
                pre_if_parts = []

            else_index = None
            depth = 0
            for i in range(if_index + 1, len(parts)):
                part = parts[i]
                if part == "IF":
                    depth += 1
                    continue
                if part == "ELSE":
                    if depth == 0:
                        else_index = i
                        break
                    depth -= 1

            if else_index is not None:
                after_if_parts = parts[if_index + 1 : else_index]
                false_parts = parts[else_index + 1 :]
            else:
                after_if_parts = parts[if_index + 1 :]
                false_parts = []

            if setup_before_if or if_index == 0:
                cond, consumed = self._consume_condition(after_if_parts)
                true_parts = after_if_parts[consumed:]
            else:
                cond = self._evaluate_expr(pre_if_parts)
                if not isinstance(cond, bool):
                    cond = bool(cond)
                true_parts = after_if_parts

            selected = true_parts if cond else false_parts
            return self._evaluate_exec_parts(selected)

        if "SEQ" in parts:
            seq_index = parts.index("SEQ")
            left = parts[:seq_index]
            right = parts[seq_index + 1 :]
            if left:
                self._evaluate_exec_parts(left)
            return self._evaluate_exec_parts(right)

        if "=" in parts:
            eq_index = parts.index("=")
            name_token = self._assignment_name(parts, eq_index)

            rhs_parts = parts[eq_index + 1 :]
            if not rhs_parts:
                raise MoodError("Assignment missing value after c:")

            operator_tokens = {
                "**",
                "*",
                "/",
                "+",
                "-",
                ">",
                "<",
                "==",
                "!=",
                "!==",
                "IF",
                "ELSE",
                "=",
                "sqrt",
            }

            if len(rhs_parts) > 1 and rhs_parts[1] not in operator_tokens:
                pure_rhs_atoms = not any(token in operator_tokens for token in rhs_parts)
                tail_reads_assigned_var = (
                    isinstance(rhs_parts[-1], tuple)
                    and len(rhs_parts[-1]) == 2
                    and rhs_parts[-1][0] == "var"
                    and rhs_parts[-1][1] == name_token
                )

                if pure_rhs_atoms:
                    if tail_reads_assigned_var:
                        value = self._evaluate_exec_parts(rhs_parts[:-1])
                        remaining = [rhs_parts[-1]]
                    else:
                        value = self._evaluate_exec_parts(rhs_parts)
                        remaining = []
                else:
                    value = self._evaluate_exec_parts([rhs_parts[0]])
                    remaining = rhs_parts[1:]
            else:
                value = self._evaluate_exec_parts(rhs_parts)
                remaining = []

            self.vars[name_token] = value
            if remaining:
                return self._evaluate_exec_parts(remaining)
            return None

        sep_index = None
        for i, p in enumerate(parts):
            if p in (":#", ":|"):
                sep_index = i
                break
        if sep_index is not None:
            left = parts[:sep_index]
            right = parts[sep_index + 1 :]

            left_result = self._evaluate_exec_parts(left) if left else ""
            right_result = self._evaluate_exec_parts(right) if right else ""

            return str(left_result) + str(right_result)

        return self._evaluate_expr(parts)

    def _flush_block(self, state: BlockState) -> None:
        if state.mode == "text":
            if state.text_buffer:
                full = "".join(state.text_buffer)
                self.stack.append(full)
                if state.print_pending and state.print_point is not None:
                    to_print = "".join(state.text_buffer[state.print_point:])
                    print(to_print)
                elif state.print_pending:
                    print(full if full is not None else "")
                state.text_buffer.clear()
            else:
                if state.print_pending:
                    print("")
            state.print_pending = False
            state.print_point = None
            return

        parts_snapshot = list(state.exec_parts)
        result = self._evaluate_exec_parts(state.exec_parts)
        if result is not None:
            if state.inline_exec:
                state.text_buffer.append(str(result))
            else:
                self.stack.append(result)
        if state.print_pending and not state.inline_exec:
            printed = False
            if state.print_point is not None and state.print_point < len(parts_snapshot):
                try:
                    suffix = parts_snapshot[state.print_point:]
                    val = self._evaluate_exec_parts(suffix)
                    if val is not None:
                        print(val)
                        printed = True
                except Exception:
                    printed = False

            if not printed and state.print_point is None and result is not None:
                print(result)
                printed = True

            if not printed:
                try:
                    eq_indices = [i for i, p in enumerate(parts_snapshot) if p == "="]
                    if eq_indices:
                        last_eq = eq_indices[-1]
                        name = self._assignment_name(parts_snapshot, last_eq)
                        if name in self.vars:
                            print(self.vars[name])
                            printed = True
                except Exception:
                    printed = False

            if not printed:
                if self.stack:
                    print(self.stack[-1])
                else:
                    print("")
            state.print_pending = False
        state.exec_parts.clear()
        state.inline_exec = False
        state.mode = "text"
        state.print_point = None

    def run(self, code: str) -> List[object]:
        tokens = self.tokenize(code)
        state = BlockState()
        index = 0

        while index < len(tokens):
            token = tokens[index]

            if token == ":0":
                state.print_pending = True
                if state.mode == "text":
                    state.print_point = len(state.text_buffer)
                else:
                    state.print_point = len(state.exec_parts)
                index += 1
                continue

            if token == ";)":
                if state.mode == "text":
                    state.inline_exec = bool(state.text_buffer)
                else:
                    state.inline_exec = False
                state.mode = "exec"
                state.exec_parts = []
                index += 1
                continue

            if token == ":x":
                self._flush_block(state)
                index += 1
                continue

            if state.mode == "text":
                value, index = self._text_value(token, tokens, index)
                if value:
                    state.text_buffer.append(value)
                continue

            index = self._exec_step(token, tokens, index, state)

        self._flush_block(state)
        if state.mode == "text" and state.text_buffer:
            self._flush_block(state)
        return self.stack


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a MOOD program.")
    parser.add_argument("file", nargs="?", help="Path to a MOOD source file.")
    args = parser.parse_args()

    interpreter = Interpreter()

    if args.file:
        with open(args.file, "r", encoding="utf-8") as handle:
            interpreter.run(handle.read().strip())
        return

    print("MOOD REPL. Paste a single-line program and press Enter. Ctrl-D to exit.")
    print("Tip: Use :0 to print, otherwise results stay on the stack.")
    for line in sys.stdin:
        source = line.strip()
        if not source:
            continue
        try:
            result = interpreter.run(source)
            if result and ":0" not in source:
                print(f"Stack: {result}")
        except Exception as exc:
            print(f"Error: {exc}")


if __name__ == "__main__":
    main()
