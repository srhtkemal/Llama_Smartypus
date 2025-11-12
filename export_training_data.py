import pymongo
import csv
from datetime import datetime
import os
from dotenv import load_dotenv
from bson import ObjectId


load_dotenv('.env')


MONGO_URI = os.getenv('DB_URI')
if not MONGO_URI:
    raise Exception("DB_URI not found")

client = pymongo.MongoClient(MONGO_URI)


db_name = MONGO_URI.split('/')[-1].split('?')[0]
if not db_name or db_name == '':
    db_name = 'production'

db = client[db_name]

# Collections
aquariums = db['aquariums']
questions = db['questions']
users = db['users']
ai_answers = db['aianswers']

def export_to_csv(output_file='training_data.csv'):
    """
    creates a CSV file containing training data exported from MongoDB
    """
    
    print(f"Connection: {MONGO_URI.split('@')[1] if '@' in MONGO_URI else MONGO_URI}")
    print(f"Database: {db_name}")
    print(f"Fetching data...\n")
    
    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = [
            'partner1_name',
            'partner2_name', 
            'day_no',
            'daily_question',
            'partner1_answer',
            'partner2_answer',
            'user_question',
            'smartypus_answer'
        ]
        
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames, quoting=csv.QUOTE_ALL)
        writer.writeheader()
        
        row_count = 0
        
        
        all_questions = list(questions.find())
        partner_pairs = {}
        
        for question in all_questions:
            partner1_id = question.get('partner1_id')
            partner2_id = question.get('partner2_id')
            
            if partner1_id and partner2_id:
                pair_key = tuple(sorted([str(partner1_id), str(partner2_id)]))
                if pair_key not in partner_pairs:
                    partner_pairs[pair_key] = {
                        'questions': [],
                        'partner1_id': partner1_id,
                        'partner2_id': partner2_id
                    }
                partner_pairs[pair_key]['questions'].append(question)
        
        print(f"Found {len(partner_pairs)} different partner pairs.")
        
        
        all_ai_list = list(ai_answers.find())
        print(f"Total {len(all_ai_list)} AI answers found.\n")
        
        # For each partner pair 
        for pair_key, pair_data in partner_pairs.items():
            pair_questions = pair_data['questions']
            partner1_id = pair_data['partner1_id']
            partner2_id = pair_data['partner2_id']
            
            partner1 = users.find_one({'_id': partner1_id})
            partner2 = users.find_one({'_id': partner2_id})
            
            if not partner1 or not partner2:
                continue
            
            partner1_name = partner1.get('username', 'Unknown')
            partner2_name = partner2.get('username', 'Unknown')
            
            # find aquarium for this partner pair
            aquarium = aquariums.find_one({
                '$or': [
                    {'partner1_id': partner1_id, 'partner2_id': partner2_id},
                    {'partner1_id': partner2_id, 'partner2_id': partner1_id}
                ]
            })
            
            # Sort questions by day_no
            pair_questions.sort(key=lambda x: x.get('dayNo', 0))
            
            if aquarium:
                # if aquarium found get ai answers for this aquarium
                aquarium_id = aquarium.get('_id')
                ai_responses = [ai for ai in all_ai_list if ai.get('aquariumId') == aquarium_id]
                
                print(f"{partner1_name} - {partner2_name}: {len(ai_responses)} AI answers")
                
                if ai_responses:
                    #  match each ai response with each question
                    for ai_response in ai_responses:
                        user_question = ai_response.get('aiQuestionTitle', '')
                        smartypus_answer = ai_response.get('aiQuestionAnswer', '')
                        
                        for question in pair_questions:
                            row = {
                                'partner1_name': partner1_name,
                                'partner2_name': partner2_name,
                                'day_no': question.get('dayNo', ''),
                                'daily_question': question.get('questionTitle', ''),
                                'partner1_answer': question.get('partner1_answer', ''),
                                'partner2_answer': question.get('partner2_answer', ''),
                                'user_question': user_question,
                                'smartypus_answer': smartypus_answer
                            }
                            writer.writerow(row)
                            row_count += 1
                else:
                    # if no ai responses just write questions
                    for question in pair_questions:
                        row = {
                            'partner1_name': partner1_name,
                            'partner2_name': partner2_name,
                            'day_no': question.get('dayNo', ''),
                            'daily_question': question.get('questionTitle', ''),
                            'partner1_answer': question.get('partner1_answer', ''),
                            'partner2_answer': question.get('partner2_answer', ''),
                            'user_question': '',
                            'smartypus_answer': ''
                        }
                        writer.writerow(row)
                        row_count += 1
            else:
                # if no aquarium found just write questions
                print(f"{partner1_name} - {partner2_name}: No aquarium, only adding questions")
                for question in pair_questions:
                    row = {
                        'partner1_name': partner1_name,
                        'partner2_name': partner2_name,
                        'day_no': question.get('dayNo', ''),
                        'daily_question': question.get('questionTitle', ''),
                        'partner1_answer': question.get('partner1_answer', ''),
                        'partner2_answer': question.get('partner2_answer', ''),
                        'user_question': '',
                        'smartypus_answer': ''
                    }
                    writer.writerow(row)
                    row_count += 1
        
        # check for AI answers without matching aquarium
        print("\nChecking for unmatched AI answers...")
        matched_aquarium_ids = set()
        for aquarium in aquariums.find():
            matched_aquarium_ids.add(aquarium.get('_id'))
        
        orphan_count = 0
        for ai_response in all_ai_list:
            aquarium_id = ai_response.get('aquariumId')
            if aquarium_id not in matched_aquarium_ids:
                user_question = ai_response.get('aiQuestionTitle', '')
                smartypus_answer = ai_response.get('aiQuestionAnswer', '')
                
                row = {
                    'partner1_name': 'Unknown',
                    'partner2_name': '',
                    'day_no': '',
                    'daily_question': '',
                    'partner1_answer': '',
                    'partner2_answer': '',
                    'user_question': user_question,
                    'smartypus_answer': smartypus_answer
                }
                writer.writerow(row)
                row_count += 1
                orphan_count += 1
        
        if orphan_count > 0:
            print(f"Warning: {orphan_count} AI answers were added as 'Unknown' because no aquarium was found.\n")
    
    print(f"Data successfully exported to '{output_file}'!")
    print(f"Total {row_count} rows written.\n")
    
    
    total_aquariums = aquariums.count_documents({})
    total_ai_answers = ai_answers.count_documents({})
    total_questions = questions.count_documents({})
    total_users = users.count_documents({})
    
    print(f"Statistics:")
    print(f"   Total Users: {total_users}")
    print(f"   Total Aquariums: {total_aquariums}")
    print(f"   Total Daily Questions: {total_questions}")
    print(f"   Total AI Answers: {total_ai_answers}")

if __name__ == '__main__':
    try:
        export_to_csv()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()
        print("\nMongoDB connection closed.")