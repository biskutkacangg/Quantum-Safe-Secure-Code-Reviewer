# ============================================================
# pqc_agent/java_dfa.py
# Explicit Java DFA Lexical Tokenizer & Dead-Code Pruner
# ============================================================
"""
Implements a deterministic finite-automaton (DFA) Java lexical tokenizer
followed by structural dead-code pruning prior to JCA pattern matching:

  1. `tokenize_java_dfa(source_code)` — Finite-state lexer with explicit states
     (START, SLASH, LINE_COMMENT, BLOCK_COMMENT, BLOCK_COMMENT_STAR, STRING,
      STRING_ESC, CHAR, CHAR_ESC, IDENT, NUMBER, OP). Physically drops all
     `//` and `/* ... */` comments while preserving exact (line, col).

  2. `prune_java_dead_code(tokens)` — Structural control-flow pruner:
     - Tracks compile-time `final boolean <NAME> = true|false;` constants
     - Prunes unreachable `if (false) { ... }` / `while (false) { ... }` bodies
     - Prunes unreachable `else { ... }` branches of `if (true)`
     - Prunes unreachable statements following unconditional `return ...;`
       or `throw ...;` within the same block scope.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

JAVA_KEYWORDS: frozenset[str] = frozenset(
    {
        "abstract",
        "assert",
        "boolean",
        "break",
        "byte",
        "case",
        "catch",
        "char",
        "class",
        "const",
        "continue",
        "default",
        "do",
        "double",
        "else",
        "enum",
        "extends",
        "false",
        "final",
        "finally",
        "float",
        "for",
        "goto",
        "if",
        "implements",
        "import",
        "instanceof",
        "int",
        "interface",
        "long",
        "native",
        "new",
        "null",
        "package",
        "private",
        "protected",
        "public",
        "return",
        "short",
        "static",
        "strictfp",
        "super",
        "switch",
        "synchronized",
        "this",
        "throw",
        "throws",
        "transient",
        "true",
        "try",
        "void",
        "volatile",
        "while",
    }
)

_TWO_CHAR_OPS: frozenset[str] = frozenset(
    {"==", "!=", "<=", ">=", "&&", "||", "++", "--", "+=", "-=", "*=", "/="}
)


@dataclass(frozen=True)
class JavaToken:
    """Single lexical token emitted by the Java DFA tokenizer."""

    kind: str
    value: str
    line: int
    col: int


def tokenize_java_dfa(source_code: str) -> list[JavaToken]:
    """
    Deterministic finite-automaton (DFA) Java lexer.
    Drops all `//` and `/* ... */` comments outside string/char literals.
    """
    tokens: list[JavaToken] = []
    state = "START"
    buf: list[str] = []
    tok_line = 1
    tok_col = 1

    line = 1
    col = 1
    i = 0
    n = len(source_code)

    def _emit_ident_or_kw(text: str, ln: int, cl: int) -> None:
        kind = "KEYWORD" if text in JAVA_KEYWORDS else "IDENT"
        tokens.append(JavaToken(kind=kind, value=text, line=ln, col=cl))

    while i < n:
        ch = source_code[i]

        if state == "START":
            if ch == "\n":
                line += 1
                col = 1
                i += 1
                continue
            if ch in (" ", "\t", "\r"):
                col += 1
                i += 1
                continue
            if ch == "/":
                state = "SLASH"
                tok_line, tok_col = line, col
                col += 1
                i += 1
                continue
            if ch == '"':
                state = "STRING"
                buf = [ch]
                tok_line, tok_col = line, col
                col += 1
                i += 1
                continue
            if ch == "'":
                state = "CHAR"
                buf = [ch]
                tok_line, tok_col = line, col
                col += 1
                i += 1
                continue
            if ch.isalpha() or ch in ("_", "$"):
                state = "IDENT"
                buf = [ch]
                tok_line, tok_col = line, col
                col += 1
                i += 1
                continue
            if ch.isdigit():
                state = "NUMBER"
                buf = [ch]
                tok_line, tok_col = line, col
                col += 1
                i += 1
                continue

            single_map = {
                "{": "LBRACE",
                "}": "RBRACE",
                "(": "LPAREN",
                ")": "RPAREN",
                "[": "LBRACK",
                "]": "RBRACK",
                ";": "SEMI",
                ".": "DOT",
                ",": "COMMA",
            }
            if ch in single_map:
                tokens.append(JavaToken(single_map[ch], ch, line, col))
                col += 1
                i += 1
                continue

            nxt = source_code[i + 1] if i + 1 < n else ""
            if (ch + nxt) in _TWO_CHAR_OPS:
                tokens.append(JavaToken("OP", ch + nxt, line, col))
                col += 2
                i += 2
                continue

            tokens.append(JavaToken("OP", ch, line, col))
            col += 1
            i += 1
            continue

        if state == "SLASH":
            if ch == "/":
                state = "LINE_COMMENT"
                col += 1
                i += 1
                continue
            if ch == "*":
                state = "BLOCK_COMMENT"
                col += 1
                i += 1
                continue
            if ch == "=":
                tokens.append(JavaToken("OP", "/=", tok_line, tok_col))
                state = "START"
                col += 1
                i += 1
                continue
            tokens.append(JavaToken("OP", "/", tok_line, tok_col))
            state = "START"
            continue  # re-process current char in START

        if state == "LINE_COMMENT":
            if ch == "\n":
                state = "START"
                line += 1
                col = 1
            else:
                col += 1
            i += 1
            continue

        if state == "BLOCK_COMMENT":
            if ch == "*":
                state = "BLOCK_COMMENT_STAR"
                col += 1
            elif ch == "\n":
                line += 1
                col = 1
            else:
                col += 1
            i += 1
            continue

        if state == "BLOCK_COMMENT_STAR":
            if ch == "/":
                state = "START"
                col += 1
            elif ch == "*":
                col += 1
            elif ch == "\n":
                state = "BLOCK_COMMENT"
                line += 1
                col = 1
            else:
                state = "BLOCK_COMMENT"
                col += 1
            i += 1
            continue

        if state == "STRING":
            buf.append(ch)
            if ch == "\\":
                state = "STRING_ESC"
                col += 1
            elif ch == '"':
                tokens.append(JavaToken("STRING", "".join(buf), tok_line, tok_col))
                buf = []
                state = "START"
                col += 1
            elif ch == "\n":
                tokens.append(JavaToken("STRING", "".join(buf), tok_line, tok_col))
                buf = []
                state = "START"
                line += 1
                col = 1
            else:
                col += 1
            i += 1
            continue

        if state == "STRING_ESC":
            buf.append(ch)
            state = "STRING"
            if ch == "\n":
                line += 1
                col = 1
            else:
                col += 1
            i += 1
            continue

        if state == "CHAR":
            buf.append(ch)
            if ch == "\\":
                state = "CHAR_ESC"
                col += 1
            elif ch == "'":
                tokens.append(JavaToken("CHAR", "".join(buf), tok_line, tok_col))
                buf = []
                state = "START"
                col += 1
            elif ch == "\n":
                tokens.append(JavaToken("CHAR", "".join(buf), tok_line, tok_col))
                buf = []
                state = "START"
                line += 1
                col = 1
            else:
                col += 1
            i += 1
            continue

        if state == "CHAR_ESC":
            buf.append(ch)
            state = "CHAR"
            if ch == "\n":
                line += 1
                col = 1
            else:
                col += 1
            i += 1
            continue

        if state == "IDENT":
            if ch.isalnum() or ch in ("_", "$"):
                buf.append(ch)
                col += 1
                i += 1
                continue
            _emit_ident_or_kw("".join(buf), tok_line, tok_col)
            buf = []
            state = "START"
            continue  # re-process current char in START

        if state == "NUMBER":
            if ch.isalnum() or ch in ("_", "."):
                buf.append(ch)
                col += 1
                i += 1
                continue
            tokens.append(JavaToken("NUMBER", "".join(buf), tok_line, tok_col))
            buf = []
            state = "START"
            continue  # re-process current char in START

    # Flush trailing buffer at EOF
    if state == "SLASH":
        tokens.append(JavaToken("OP", "/", tok_line, tok_col))
    elif state == "IDENT" and buf:
        _emit_ident_or_kw("".join(buf), tok_line, tok_col)
    elif state == "NUMBER" and buf:
        tokens.append(JavaToken("NUMBER", "".join(buf), tok_line, tok_col))
    elif state in ("STRING", "STRING_ESC") and buf:
        tokens.append(JavaToken("STRING", "".join(buf), tok_line, tok_col))
    elif state in ("CHAR", "CHAR_ESC") and buf:
        tokens.append(JavaToken("CHAR", "".join(buf), tok_line, tok_col))

    return tokens


def _collect_const_booleans(tokens: list[JavaToken]) -> dict[str, bool]:
    """Identify simple compile-time `final boolean <NAME> = true|false;` constants."""
    consts: dict[str, bool] = {}
    i = 0
    n = len(tokens)
    while i < n:
        if (
            tokens[i].kind == "KEYWORD"
            and tokens[i].value == "final"
            and i + 4 < n
            and tokens[i + 1].value == "boolean"
            and tokens[i + 2].kind == "IDENT"
            and tokens[i + 3].value == "="
            and tokens[i + 4].value in ("true", "false")
        ):
            consts[tokens[i + 2].value] = tokens[i + 4].value == "true"
        i += 1
    return consts


def _eval_const_bool(
    cond_tokens: list[JavaToken], const_bools: dict[str, bool]
) -> bool | None:
    """Evaluate simple constant Java boolean expressions statically."""
    toks = list(cond_tokens)
    while (
        len(toks) >= 2
        and toks[0].kind == "LPAREN"
        and toks[-1].kind == "RPAREN"
    ):
        # Strip only matching outer parens
        depth = 0
        matched = True
        for idx, tk in enumerate(toks):
            if tk.kind == "LPAREN":
                depth += 1
            elif tk.kind == "RPAREN":
                depth -= 1
                if depth == 0 and idx != len(toks) - 1:
                    matched = False
                    break
        if matched:
            toks = toks[1:-1]
        else:
            break

    if not toks:
        return None
    if len(toks) == 1:
        val = toks[0].value
        if val == "true":
            return True
        if val == "false":
            return False
        if toks[0].kind == "IDENT" and val in const_bools:
            return const_bools[val]
        return None

    if len(toks) >= 2 and toks[0].value == "!":
        inner = _eval_const_bool(toks[1:], const_bools)
        return None if inner is None else (not inner)

    if len(toks) == 3 and toks[1].value in ("==", "!="):
        lhs, op, rhs = toks[0], toks[1].value, toks[2]
        if lhs.kind in ("NUMBER", "KEYWORD") and rhs.kind in ("NUMBER", "KEYWORD"):
            if lhs.value in ("true", "false") and rhs.value in ("true", "false"):
                eq = lhs.value == rhs.value
                return eq if op == "==" else (not eq)
            try:
                eq = float(lhs.value) == float(rhs.value)
                return eq if op == "==" else (not eq)
            except ValueError:
                return None

    # Handle `false && ...` / `true || ...` short-circuits
    if any(t.value == "&&" for t in toks):
        idx = next(j for j, t in enumerate(toks) if t.value == "&&")
        left = _eval_const_bool(toks[:idx], const_bools)
        if left is False:
            return False
        right = _eval_const_bool(toks[idx + 1 :], const_bools)
        if left is True and right is not None:
            return right
        if right is False:
            return False
    if any(t.value == "||" for t in toks):
        idx = next(j for j, t in enumerate(toks) if t.value == "||")
        left = _eval_const_bool(toks[:idx], const_bools)
        if left is True:
            return True
        right = _eval_const_bool(toks[idx + 1 :], const_bools)
        if left is False and right is not None:
            return right
        if right is True:
            return True

    return None


def _match_balanced(tokens: list[JavaToken], start_idx: int, open_k: str, close_k: str) -> int:
    """Return index of matching closing token, or len(tokens) - 1 if unbalanced."""
    depth = 0
    n = len(tokens)
    for j in range(start_idx, n):
        if tokens[j].kind == open_k:
            depth += 1
        elif tokens[j].kind == close_k:
            depth -= 1
            if depth == 0:
                return j
    return n - 1


def _extract_stmt_or_block(tokens: list[JavaToken], idx: int) -> tuple[list[JavaToken], int, bool]:
    """Return (body_tokens, next_idx_after_body, is_block)."""
    n = len(tokens)
    if idx >= n:
        return [], n, False
    if tokens[idx].kind == "LBRACE":
        end_b = _match_balanced(tokens, idx, "LBRACE", "RBRACE")
        return tokens[idx + 1 : end_b], end_b + 1, True

    # Single statement ending at top-level `;` (respecting nested parens/braces)
    p_depth = 0
    b_depth = 0
    for j in range(idx, n):
        k = tokens[j].kind
        if k == "LPAREN":
            p_depth += 1
        elif k == "RPAREN" and p_depth > 0:
            p_depth -= 1
        elif k == "LBRACE":
            b_depth += 1
        elif k == "RBRACE" and b_depth > 0:
            b_depth -= 1
        elif k == "SEMI" and p_depth == 0 and b_depth == 0:
            return tokens[idx : j + 1], j + 1, False
    return tokens[idx:], n, False


def _prune_block(tokens: list[JavaToken], const_bools: dict[str, bool], is_method_or_block: bool = False) -> list[JavaToken]:
    """Recursively prune dead `if (false)`/`while (false)`/`else` and post-return statements."""
    out: list[JavaToken] = []
    i = 0
    n = len(tokens)

    while i < n:
        tok = tokens[i]

        # 1. Dead-code check on `if (...)` and `while (...)`
        if tok.kind == "KEYWORD" and tok.value in ("if", "while"):
            if i + 1 < n and tokens[i + 1].kind == "LPAREN":
                cond_end = _match_balanced(tokens, i + 1, "LPAREN", "RPAREN")
                cond_toks = tokens[i + 2 : cond_end]
                const_val = _eval_const_bool(cond_toks, const_bools)

                then_toks, after_then, then_is_block = _extract_stmt_or_block(tokens, cond_end + 1)

                if tok.value == "if":
                    has_else = after_then < n and tokens[after_then].kind == "KEYWORD" and tokens[after_then].value == "else"
                    else_toks: list[JavaToken] = []
                    else_is_block = False
                    next_idx = after_then
                    if has_else:
                        else_toks, next_idx, else_is_block = _extract_stmt_or_block(tokens, after_then + 1)

                    if const_val is False:
                        if has_else:
                            out.extend(_prune_block(else_toks, const_bools, is_method_or_block=else_is_block))
                        i = next_idx
                        continue
                    elif const_val is True:
                        out.extend(_prune_block(then_toks, const_bools, is_method_or_block=then_is_block))
                        i = next_idx
                        continue
                    else:
                        out.extend(tokens[i : cond_end + 1])
                        pruned_then = _prune_block(then_toks, const_bools, is_method_or_block=then_is_block)
                        if then_is_block:
                            out.append(JavaToken("LBRACE", "{", tokens[cond_end + 1].line, tokens[cond_end + 1].col))
                            out.extend(pruned_then)
                            out.append(JavaToken("RBRACE", "}", tokens[after_then - 1].line, tokens[after_then - 1].col))
                        else:
                            out.extend(pruned_then)
                        if has_else:
                            out.append(tokens[after_then])  # 'else'
                            pruned_else = _prune_block(else_toks, const_bools, is_method_or_block=else_is_block)
                            if else_is_block:
                                out.append(JavaToken("LBRACE", "{", tokens[after_then + 1].line, tokens[after_then + 1].col))
                                out.extend(pruned_else)
                                out.append(JavaToken("RBRACE", "}", tokens[next_idx - 1].line, tokens[next_idx - 1].col))
                            else:
                                out.extend(pruned_else)
                        i = next_idx
                        continue

                else:  # while (...)
                    if const_val is False:
                        i = after_then
                        continue
                    out.extend(tokens[i : cond_end + 1])
                    pruned_body = _prune_block(then_toks, const_bools, is_method_or_block=then_is_block)
                    if then_is_block:
                        out.append(JavaToken("LBRACE", "{", tokens[cond_end + 1].line, tokens[cond_end + 1].col))
                        out.extend(pruned_body)
                        out.append(JavaToken("RBRACE", "}", tokens[after_then - 1].line, tokens[after_then - 1].col))
                    else:
                        out.extend(pruned_body)
                    i = after_then
                    continue

        # 2. Nested block `{ ... }`
        if tok.kind == "LBRACE":
            end_b = _match_balanced(tokens, i, "LBRACE", "RBRACE")
            out.append(tok)
            out.extend(_prune_block(tokens[i + 1 : end_b], const_bools, is_method_or_block=True))
            if end_b < n:
                out.append(tokens[end_b])
            i = end_b + 1
            continue

        # 3. Unconditional `return ...;` or `throw ...;` at block level terminates block
        if is_method_or_block and tok.kind == "KEYWORD" and tok.value in ("return", "throw"):
            stmt_toks, after_stmt, _ = _extract_stmt_or_block(tokens, i)
            out.extend(stmt_toks)
            # Only prune remaining statements up to next `case`/`default` if inside switch, else stop block
            rest = tokens[after_stmt:]
            if any(rt.kind == "KEYWORD" and rt.value in ("case", "default") for rt in rest):
                i = after_stmt
                continue
            break

        out.append(tok)
        i += 1

    return out


def _reconstruct_lines(tokens: list[JavaToken]) -> dict[int, str]:
    """Reassemble active tokens back into cleaned line strings indexed by 1-based line."""
    lines_map: dict[int, list[JavaToken]] = {}
    for t in tokens:
        lines_map.setdefault(t.line, []).append(t)

    reconstructed: dict[int, str] = {}
    no_space_before = {".", "(", ")", "[", "]", ";", ","}
    no_space_after = {".", "(", "[", "!"}

    for ln, tks in lines_map.items():
        parts: list[str] = []
        for idx, t in enumerate(tks):
            if idx == 0:
                parts.append(t.value)
                continue
            prev = tks[idx - 1]
            if t.value in no_space_before or prev.value in no_space_after:
                parts.append(t.value)
            else:
                parts.append(" " + t.value)
        reconstructed[ln] = "".join(parts)
    return reconstructed


def prune_java_dead_code(tokens: list[JavaToken]) -> dict[str, Any]:
    """
    Prune dead code from Java DFA token stream and return active code lines
    plus telemetry on pruned lines/tokens.
    """
    const_bools = _collect_const_booleans(tokens)
    active_tokens = _prune_block(tokens, const_bools, is_method_or_block=False)
    active_lines = _reconstruct_lines(active_tokens)

    all_lines = {t.line for t in tokens}
    kept_lines = set(active_lines.keys())
    pruned_lines = sorted(all_lines - kept_lines)

    return {
        "active_tokens": active_tokens,
        "active_lines": active_lines,
        "pruned_line_numbers": pruned_lines,
        "token_count": len(tokens),
        "active_token_count": len(active_tokens),
    }


def analyze_java_dfa(source_code: str) -> dict[str, Any]:
    """Run full Stage 1 Java DFA tokenization + comment & dead-code pruning."""
    tokens = tokenize_java_dfa(source_code)
    pruned = prune_java_dead_code(tokens)
    return pruned
