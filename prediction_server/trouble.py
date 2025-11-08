import ast
import dis

code = """
from ai_engine.server import run_api_server
run_api_server()
"""
tree = ast.parse(code)
print(ast.dump(tree, indent=4))

def hello():
    from ai_engine.server import run_api_server
    run_api_server()

dis.dis(hello)