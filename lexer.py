import sys
import re

KEYWORDS = {
    "if", "else", "for", "in", "while", "print", "range"
}
LOGICAL_OPS = {"and", "or", "not"}

token_specification = [
    ("FLOAT",    r'\d+\.\d+'),
    ("INTEGER",  r'\d+'),
    ("STRING",   r'"[^"]*"'),
    ("ID",       r'[A-Za-z_][A-Za-z0-9_]*'),
    ("OP",       r'==|!=|>=|<=|\+|-|\*|/|>|<|='),
    ("COLON",    r':'),
    ("LPAREN",   r'\('),
    ("RPAREN",   r'\)'),
    ("NEWLINE",  r'\n'),
    ("SKIP",     r'[ \t]+'),
    ("MISMATCH", r'.'),
]

tok_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in token_specification)

def tokenize(code):
    tokens = []
    lines = code.split('\n')
    indent_stack = [0]
    line_num = 0

    for line in lines:
        line_num += 1

        # Count leading spaces
        stripped = line.lstrip()
        if not stripped:
            continue

        indent = len(line) - len(stripped)

        # INDENT
        if indent > indent_stack[-1]:
            indent_stack.append(indent)
            tokens.append(("INDENT", "", line_num))

        # DEDENT
        while indent < indent_stack[-1]:
            indent_stack.pop()
            tokens.append(("DEDENT", "", line_num))

        # Tokenize the actual line content
        for mo in re.finditer(tok_regex, stripped):
            kind = mo.lastgroup
            value = mo.group()

            if kind == "ID":
                if value in KEYWORDS:
                    tokens.append(("KEYWORD", value, line_num))
                elif value in LOGICAL_OPS:
                    tokens.append(("LOGICAL_OP", value, line_num))
                else:
                    tokens.append(("IDENTIFIER", value, line_num))

            elif kind in ("INTEGER", "FLOAT", "STRING", "OP",
                          "COLON", "LPAREN", "RPAREN"):
                tokens.append((kind, value, line_num))

            elif kind == "MISMATCH":
                tokens.append(("LEXICAL_ERROR", value, line_num))

        tokens.append(("NEWLINE", "\\n", line_num))

    # Close remaining indents
    while len(indent_stack) > 1:
        indent_stack.pop()
        tokens.append(("DEDENT", "", line_num))

    return tokens


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python py_lexer.py <filename.py>")
        sys.exit(1)

    filename = sys.argv[1]

    try:
        with open(filename, "r") as file:
            code = file.read()
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        sys.exit(1)

    tokens = tokenize(code)

    print("\nTOKENS:")
    print("-" * 40)
    for token in tokens:
        print(token)