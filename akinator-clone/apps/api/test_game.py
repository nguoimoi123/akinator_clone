import requests
import json

# Start a game
print("=== AKINATOR GAME TEST ===\n")
response = requests.post('http://localhost:8000/api/game/start', json={})
data = response.json()

print(f"Game ID: {data['game_id']}")
print(f"Session ID: {data['session_id']}")
print(f"\nFirst Question (English): {data['first_question']['text_en']}")
print(f"First Question (Vietnamese): {data['first_question']['text_vi']}")
print(f"\nTotal questions available: {data['total_questions_available']}")

# Test with an answer (YES - it's a real person)
game_id = data['game_id']
session_id = data['session_id']
question_id = data['first_question']['id']

print("\n\n=== TESTING ANSWER (YES) ===\n")
answer_response = requests.post(
    'http://localhost:8000/api/game/answer',
    json={
        'game_id': game_id,
        'session_id': session_id,
        'question_id': question_id,
        'answer': 'yes'
    }
)
answer_data = answer_response.json()
print(f"Status Code: {answer_response.status_code}")

if 'next_question' in answer_data and answer_data['next_question']:
    print(f"Next Question: {answer_data['next_question']['text_en']}")
    print(f"Next Question (VI): {answer_data['next_question']['text_vi']}")

if 'top_candidates' in answer_data:
    print(f"\nTop candidates: {len(answer_data['top_candidates'])}")
    if len(answer_data['top_candidates']) > 0:
        for i, candidate in enumerate(answer_data['top_candidates'][:5]):
            print(f"  {i+1}. {candidate['name']} (score: {candidate.get('score', 0):.2f})")

print(f"\nTotal candidates in game: {answer_data.get('total_candidates', 0)}")
print(f"Ready to guess: {answer_data.get('ready_to_guess', False)}")
print(f"\nResponse structure: {list(answer_data.keys())}")
