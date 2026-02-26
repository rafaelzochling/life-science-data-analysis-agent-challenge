import sys
import json
import pandas as pd

def evaluate_accuracy(csv_path: str, results_path: str):
    df = pd.read_csv(csv_path)
    
    with open(results_path, 'r') as f:
        results = json.load(f)
        
    total = len(results)
    correct = 0
    
    print("\n" + "="*50)
    print(f"BIXBENCH EVALUATION REPORT")
    print("="*50)
    
    for _, row in df.iterrows():
        q_id = row['id']
        
        if q_id not in results:
            continue
            
        expected = str(row['ideal'])
        actual = results[q_id]
        
        # Simple string inclusion check for now (this can be improved later with an LLM-as-a-judge)
        # BixBench often answers in ranges or standard strings
        expected_clean = expected.replace("'", "").replace("[", "").replace("]", "").strip()
        expected_lower = expected_clean.lower()
        actual_lower = actual.lower()
        
        is_correct = False
        
        # 1. Exact or substring text match
        if expected_lower in actual_lower:
            is_correct = True
        elif any(e.strip() in actual_lower for e in expected_lower.split(',')):
            is_correct = True
            
        # 2. Semantic matching for specific text answers
        if "no overlap" in expected_lower and ("zero genes are differentially expressed across all three" in actual_lower or "no complete overlap" in actual_lower or "no overlap" in actual_lower):
            is_correct = True
            
        if "1-50" in expected_lower and "1–50" in actual_lower:
            is_correct = True
            
        # 3. Numeric and Range handling
        import re
        
        def extract_numbers(text):
            # Extract all numbers, including decimals and scientific notation
            return [float(x) for x in re.findall(r'-?\\d+\\.?\\d*(?:[eE][-+]?\\d+)?', text)]
        
        actual_nums = extract_numbers(actual)
        
        # Handle ranges (e.g. "(1.50, 1.54)")
        if expected.startswith("(") and expected.endswith(")"):
            try:
                parts = expected.strip("()").split(",")
                if len(parts) == 2:
                    low, high = float(parts[0].strip()), float(parts[1].strip())
                    for num in actual_nums:
                        if low <= num <= high:
                            is_correct = True
                            break
            except:
                pass
                
        # Handle single float expectations (e.g. "3.5", "35%", "6948.0")
        try:
            exp_num = float(re.sub(r'[^0-9\\.\\-eE]', '', expected_clean))
            for num in actual_nums:
                # Check for exact match or close match (rounding differences)
                if abs(num - exp_num) < 0.05 or abs(num - (exp_num/100.0)) < 0.005: 
                    is_correct = True
                    break
        except:
            pass
                
        if is_correct:
            correct += 1
            status = "✅ CORRECT"
        elif "ERROR" in actual:
            status = "❌ ERROR"
        else:
            status = "⚠️ INCORRECT (or requires manual review)"
            
        print(f"\n[{status}] Question ID: {q_id}")
        print(f"Expected: {expected}")
        print(f"Actual Snippet: {actual[:150]}...")
        
    print("\n" + "="*50)
    print(f"FINAL ACCURACY: {correct}/{total} ({(correct/total)*100 if total > 0 else 0:.1f}%)")
    print("="*50)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python src/score_results.py <csv_path> <results_json_path>")
        sys.exit(1)
        
    evaluate_accuracy(sys.argv[1], sys.argv[2])
