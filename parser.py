from lexer import tokenize
import sys

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current_token(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def eat(self, token_type):
        token = self.current_token()
        if token and token[0] == token_type:
            self.pos += 1
        else:
            self.error(f"Expected {token_type}, got {token}")

    def error(self, message, suggestion=None):
        token = self.current_token()
        line = token[2] if token else "EOF"

        print(f"\nSyntax Error at line {line}: {message}")

        if suggestion:
            print(f"Suggestion: {suggestion}")

        sys.exit(1)

    # program → statement*
    def parse(self):
        while self.current_token():
            self.statement()

        print("Parsing Successful ✔")

    # statement
    def statement(self):
        token = self.current_token()

        if token[0] == "IDENTIFIER":
            self.assignment()

        elif token[0] == "KEYWORD" and token[1] == "if":
            self.if_statement()

        elif token[0] == "KEYWORD" and token[1] == "print":
            self.print_statement()

        else:
            self.error(
            f"Unexpected token '{token[1]}'",
            "Check statement syntax."
        )

    # assignment → IDENTIFIER '=' expression NEWLINE
    def assignment(self):
        self.eat("IDENTIFIER")

        token = self.current_token()
        if token[0] != "OP" or token[1] != "=":
            self.error(
            "Invalid assignment statement.",
            "Use '=' to assign value."
        )

        self.eat("OP")
        self.expression()
        self.eat("NEWLINE")

    # if_stmt
    def if_statement(self):
        self.eat("KEYWORD")  # if

    # Detect assignment inside condition
        if self.current_token()[0] == "IDENTIFIER":
            lookahead = self.tokens[self.pos + 1]
            if lookahead[0] == "OP" and lookahead[1] == "=":
                self.error(
                "Assignment used inside if condition.",
                "Did you mean '==' instead of '=' ?"
            )

        self.expression()

    # Smart colon detection
        token = self.current_token()
        if token[0] != "COLON":
            self.error(
            "Missing ':' after if condition.",
            "Add ':' at the end of the if statement."
        )

        self.eat("COLON")
        self.eat("NEWLINE")

    # Smart indentation detection
        if self.current_token()[0] != "INDENT":
            self.error(
            "Expected indentation after if statement.",
            "Indent the block using 4 spaces."
        )

        self.eat("INDENT")

        while self.current_token()[0] != "DEDENT":
            self.statement()

        self.eat("DEDENT")

    # print_stmt
    def print_statement(self):
        self.eat("KEYWORD")  # print

        if self.current_token()[0] != "LPAREN":
            self.error(
            "Missing '(' after print.",
            "Use print(expression)"
        )

        self.eat("LPAREN")
        self.expression()

        if self.current_token()[0] != "RPAREN":
            self.error(
            "Missing ')' in print statement.",
            "Close the parenthesis in print()."
        )

        self.eat("RPAREN")
        self.eat("NEWLINE")
    # expression
    def expression(self):
        self.term()

        while self.current_token() and \
          self.current_token()[0] in ("OP", "LOGICAL_OP"):
            self.pos += 1
            self.term()
    # term
    def term(self):
        token = self.current_token()
        if token[0] in ("IDENTIFIER", "INTEGER", "FLOAT", "STRING"):
            self.pos += 1
        else:
            self.error("Invalid expression")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python parser.py <filename.py>")
        sys.exit(1)

    filename = sys.argv[1]

    with open(filename, "r") as file:
        code = file.read()

    tokens = tokenize(code)

    parser = Parser(tokens)
    parser.parse()