import ast

def legacy_agent_parser():
    # Trigger deprecated AST construct in Python 3.14
    node = ast.Str(s="execute_tool")
    return node
