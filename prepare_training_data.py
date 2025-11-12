import pandas as pd
import json

def prepare_training_data(csv_file='training_data.csv', output_file='training_dataset.jsonl'):
    """
    Converts training data from CSV format to a format suitable for TinyLlama.
    """
    
    df = pd.read_csv(csv_file)
    
    training_data = []
    
    for _, row in df.iterrows():
        # Create context (partner information and daily questions)
        context_parts = []
        
        if pd.notna(row['partner1_name']) and row['partner1_name'] != 'Unknown':
            context_parts.append(f"Partner 1: {row['partner1_name']}")
            context_parts.append(f"Partner 2: {row['partner2_name']}")
        
        if pd.notna(row['day_no']) and row['day_no'] != '':
            context_parts.append(f"Day {row['day_no']}")
        
        if pd.notna(row['daily_question']) and row['daily_question'] != '':
            context_parts.append(f"Daily Question: {row['daily_question']}")
        
        if pd.notna(row['partner1_answer']) and row['partner1_answer'] != '':
            context_parts.append(f"{row['partner1_name']}'s Answer: {row['partner1_answer']}")
        
        if pd.notna(row['partner2_answer']) and row['partner2_answer'] != '':
            context_parts.append(f"{row['partner2_name']}'s Answer: {row['partner2_answer']}")
        
        # Add AI Q&A if available
        if pd.notna(row['user_question']) and row['user_question'] != '':
            context = "\n".join(context_parts)
            
            # Prompt format
            prompt = f"""<|system|>
You are Smartypus, an empathetic AI assistant who provides relationship counseling to couples. You are a purple octopus with yellow hearts on you. You help couples by analyzing the answers they give to daily questions. Always be kind, supportive and constructive. Always respond in the same language as the question asked.
</s>
<|user|>
{context}

User Question: {row['user_question']}
</s>
<|assistant|>
{row['smartypus_answer']}
</s>"""

            training_data.append({
                "text": prompt
            })
    
    # Save in JSONL format
    with open(output_file, 'w', encoding='utf-8') as f:
        for item in training_data:
            f.write(json.dumps(item, ensure_ascii=False) + '\n')
    
    print(f"- {len(training_data)} training examples prepared and saved to '{output_file}'!")
    return len(training_data)

if __name__ == '__main__':
    prepare_training_data()