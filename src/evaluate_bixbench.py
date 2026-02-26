import sys
import os
import json
import pandas as pd
from pathlib import Path
from src.agent import run_agent

def evaluate_bixbench(csv_path: str, data_dir: str, num_questions: int = 1, target_id: str = None):
    df = pd.read_csv(csv_path)
    
    results = {}
    if os.path.exists("results_bixbench.json"):
        with open("results_bixbench.json", "r") as f:
            try:
                results = json.load(f)
            except:
                pass
    
    count = 0
    for idx, row in df.iterrows():
        q_id = row['id']
        question = row['question']
        
        if target_id and q_id != target_id:
            continue
            
        if not target_id and q_id in results:
            print(f"Skipping Question {idx + 1} (ID: {q_id}) - Already evaluated")
            continue
            
            
        if not target_id and count >= num_questions:
            break
            
        print(f"\nEvaluating Question {idx + 1} (ID: {q_id})")
        print(f"Question: {question}")
        print("-" * 40)
        
        try:
            answer = run_agent(question, data_dir)
            print("-" * 40)
            print(f"Final Answer: {answer}\n")
            results[q_id] = answer
        except Exception as e:
            print(f"Error: {e}")
            results[q_id] = f"ERROR: {e}"
            
        with open("results_bixbench.json", "w") as f:
            json.dump(results, f, indent=4)
            
        count += 1

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python src/evaluate_bixbench.py <path_to_csv> <data_dir> [num_questions] [target_id]")
        sys.exit(1)
        
    csv_path = sys.argv[1]
    data_dir = sys.argv[2]
    num_q = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    target_id = sys.argv[4] if len(sys.argv) > 4 else None
    
    evaluate_bixbench(csv_path, data_dir, num_q, target_id)
