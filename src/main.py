import typer
import json
from pathlib import Path
from dotenv import load_dotenv
from src.agent import run_agent

load_dotenv(override=True)

app = typer.Typer(help="Life Science Data Analysis Agent CLI")

@app.command()
def answer(question: str = typer.Option(..., help="The scientific question to answer"),
           data_dir: str = typer.Option(..., help="Path to the dataset directory")):
    """
    Run the agent on a single question.
    """
    typer.echo(f"Question: {question}")
    typer.echo(f"Data directory: {data_dir}\n")
    typer.echo("Thinking...\n" + "-"*40)
    
    result = run_agent(question, data_dir)
    
    typer.echo("\n" + "-"*40)
    typer.echo(f"Answer: {result}")

@app.command()
def evaluate(questions_file: str = typer.Option(..., help="Path to JSON file with questions"),
             data_dir: str = typer.Option(..., help="Path to the main data folder"),
             output_file: str = typer.Option("results.json", help="Where to save answers")):
    """
    Run the agent against a benchmark of questions (JSON format).
    """
    questions_path = Path(questions_file)
    if not questions_path.exists():
        typer.echo(f"Questions file not found: {questions_file}", err=True)
        raise typer.Exit(code=1)

    with open(questions_path, "r") as f:
        try:
            questions = json.load(f)
        except json.JSONDecodeError:
            typer.echo("Failed to parse JSON questions file.", err=True)
            raise typer.Exit(code=1)
            
    results = {}
    
    # Expected format: [{'id': '1', 'question': '...', ...}, ...]
    for idx, item in enumerate(questions):
        q_id = item.get("id", str(idx))
        question_text = item.get("question", "")
        
        typer.echo(f"\nProcessing Question {q_id}: {question_text}")
        
        # We wrap in a try-except to ensure one failure doesn't kill the batch job
        try:
            answer_text = run_agent(question_text, data_dir)
            results[q_id] = answer_text
        except Exception as e:
            typer.echo(f"Error evaluating question {q_id}: {e}", err=True)
            results[q_id] = f"ERROR: {str(e)}"
            
        # periodically save
        with open(output_file, "w") as f:
            json.dump(results, f, indent=4)
            
    typer.echo(f"\nEvaluation complete. Results saved to {output_file}")

if __name__ == "__main__":
    app()
