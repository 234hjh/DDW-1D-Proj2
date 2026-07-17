class Stack:
    def __init__(self):
        self.items = []

    def is_empty(self):
        return len(self.items) == 0

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if not self.is_empty():
            return self.items.pop()
        return None

    def peek(self):
        if not self.is_empty():
            return self.items[-1]
        return None

    def size(self):
        return len(self.items)


class EvaluateExpression:
    valid_char = '0123456789+-*/(). '

    def __init__(self, string=""):
        # Validate expression using the property setter logic
        self.expression = string

    @property
    def expression(self):
        return self._expr

    @expression.setter
    def expression(self, new_expr):
        # Check if every character is valid
        if all(char in self.valid_char for char in new_expr):
            self._expr = new_expr
        else:
            self._expr = ""

    def insert_space(self):
        # 1. Remove all spaces first
        s = self._expr.replace(" ", "")
        
        # 2. Add spaces around operators so they become their own tokens
        for char in "+-*/()":
            s = s.replace(char, f" {char} ")
        
        # 3. Return the string, splitting and joining removes multiple spaces
        return " ".join(s.split())
    
    def is_valid_expression(self):
        # 1. Check for common invalid patterns, like an operator followed by another operator
        # (excluding cases like '*-' which might be valid in some contexts, but not yours)
        invalid_patterns = ["++", "--", "**", "//", "*+", "+*", "/+", "+/", "*-", "-*", "/-", "-/"]
        
        # 2. Remove spaces to make pattern checking easier
        check_expr = self._expr.replace(" ", "")
        
        for pattern in invalid_patterns:
            if pattern in check_expr:
                return False
        return True

    def process_operator(self, operand_stack, operator_stack):
        op = operator_stack.pop()
        # Order matters! Second operand popped is left hand side
        r_operand = operand_stack.pop()
        l_operand = operand_stack.pop()

        if op == "+":
            operand_stack.push(l_operand + r_operand)
        elif op == "-":
            operand_stack.push(l_operand - r_operand)
        elif op == "*":
            operand_stack.push(l_operand * r_operand)
        elif op == "/":
            operand_stack.push(l_operand / r_operand)

    # INDENT THIS ENTIRE METHOD TO BE INSIDE THE CLASS
    def evaluate(self):
        if self.expression == "":
            return None

        operand_stack = Stack()
        operator_stack = Stack()
        expression = self.insert_space()
        tokens = expression.split()

        for token in tokens:
            if token.replace('.', '', 1).isdigit():
                operand_stack.push(float(token))
            elif token in ("+", "-", "*", "/", "(", ")"):
                if token in ("+", "-"):
                    while (not operator_stack.is_empty() and 
                           operator_stack.peek() not in ("(", ")")):
                        self.process_operator(operand_stack, operator_stack)
                    operator_stack.push(token)
                elif token in ("*", "/"):
                    while (not operator_stack.is_empty() and 
                           operator_stack.peek() in ("*", "/")):
                        self.process_operator(operand_stack, operator_stack)
                    operator_stack.push(token)
                elif token == "(":
                    operator_stack.push(token)
                elif token == ")":
                    while operator_stack.peek() != "(":
                        self.process_operator(operand_stack, operator_stack)
                    operator_stack.pop()

        while not operator_stack.is_empty():
            self.process_operator(operand_stack, operator_stack)

        return operand_stack.pop()