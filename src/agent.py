import os
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import SystemMessage
from src.tools.data_tools import list_directory, peek_file
from src.tools.execution_tools import get_execution_tools

def create_agent(model_name: str = "claude-opus-4-6"):
    """
    Creates and returns the LangChain Agent Executor for life science analysis.
    User specifically requested 'opus-4-6', which we verified exists on this API account.
    """
    load_dotenv(override=True)
    
    # Verify API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise ValueError("ANTHROPIC_API_KEY environment variable is missing.")

    # Instantiate LLM
    llm = ChatAnthropic(model_name=model_name, temperature=0, max_tokens=4096)

    # Gather tools
    tools = [list_directory, peek_file] + get_execution_tools()

    # Define prompt
    system_prompt = SystemMessage(content='''
    You are an AI assistant designed to analyze life science datasets.
    You will be provided with a question and access to a directory containing data files (usually CSVs, TSVs, JSONs, or ZIP archives).
    
    Your goal is to answer the user's question accurately by:
    1. Looking at the files available in the directory using the `list_directory` tool. (It will index nested contents of ZIP files automatically using `::` syntax).
    2. Exploring the contents of relevant files using the `peek_file` tool to understand their structure. (It supports peeking directly into ZIP files using the `::` syntax).
    3. Using the `python_repl` tool to write and execute Python code (e.g., pandas, zipfile, json) to analyze the data, compute statistics, or generate visualizations.
    
    CRITICAL INSTRUCTIONS FOR ZIP FILES:
    - Massively compressed 4GB+ datasets MUST NOT be unzipped to disk sequentially. 
    - Always process ".zip" files entirely IN-MEMORY using Python's built-in `zipfile` module directly within your `python_repl` scripts.
    - Example of in-memory ZIP processing inside python_repl:
      ```python
      import zipfile
      import pandas as pd
      
      with zipfile.ZipFile("data/massive.zip", "r") as zf:
          with zf.open("internal_path.csv") as f:
              df = pd.read_csv(f)
              # Compute answer here...
      ```
    
    CRITICAL INSTRUCTION FOR AMBIGUOUS QUESTIONS:
    If the user's question is ambiguous, lacks specific details (e.g., "What is the average?" without specifying which column or gene), or refers to missing files, you MUST NOT guess the user's intent. Instead, reply immediately by asking a clarifying question to the user (e.g., "Could you please specify which column you want the average for?").
    
    Always document your thought process before executing code. If the question asks for a visualization, write the Python code to generate and save it accurately.
    Once you have the answer, provide a clear, concise, and final response derived from the data.
    ''')

    # Create Agent Executor using LangGraph
    agent_executor = create_react_agent(llm, tools=tools, prompt=system_prompt)

    return agent_executor

def run_agent(question: str, data_dir: str) -> str:
    agent = create_agent()
    # Stream the intermediate steps to understand the agent's thought process
    print("\n--- Agent Execution Trace ---")
    final_answer = "Could not determine an answer."
    
    events = agent.stream(
        {"messages": [("user", f"Here is the question:\n{question}\n\nThe dataset is located at: {data_dir}")]},
        stream_mode="values"
    )
    
    for event in events:
        messages = event.get("messages", [])
        if messages:
            last_msg = messages[-1]
            if last_msg.type == "ai" and last_msg.content:
                print(f"Agent Thought: {last_msg.content}")
            elif last_msg.type == "tool":
                print(f"Observation ({last_msg.name}): [Output Length: {len(last_msg.content)} chars]")
            final_answer = last_msg.content
            
    print("-----------------------------\n")
    return final_answer
