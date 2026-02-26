from langchain_experimental.tools.python.tool import PythonREPLTool

# We instantiate the LangChain experimental Python REPL tool
# This provides a stateful Python shell for the agent to execute code.
from langchain_experimental.tools.python.tool import PythonREPLTool
from langchain.tools import tool

# We instantiate the LangChain experimental Python REPL tool
# This provides a stateful Python shell for the agent to execute code.
_raw_repl = PythonREPLTool()

@tool
def python_repl(query: str) -> str:
    """
    A Python shell. Use this to execute python commands. Input should be a valid python command.
    If you want to see the output of a value, you should print it out with `print(...)`.
    """
    out = _raw_repl.invoke(query)
    # TRUNCATE HUGE OUPUTS TO PREVENT API KILLED FOR CONTEXT LIMITS
    if len(out) > 4000:
        return out[:4000] + "\n... [Output heavily truncated. Do not print massive datasets, use aggregation/filtering first!]"
    return out

def get_execution_tools():
    """Returns the list of execution tools for the agent."""
    return [python_repl]
