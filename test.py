import os
from openai import OpenAI
import json

# === CONFIGURATION ===
client = OpenAI(api_key="your-api-key-here")  # Replace with your OpenAI API key


# === PART 1: THE SIMULATED CANDIDATE (The "Control Group") ===
def simulate_candidate_response(question, persona):
    """
    This function acts as the User.
    It adopts a persona to answer your questions differently.
    """
    if persona == "expert":
        system_prompt = (
            "You are a Senior Software Architect with 15 years of experience. "
            "Answer questions correctly, technically, and concisely. "
            "Mention advanced concepts like 'Race Conditions', 'Mutexes', and 'Memory Management'."
        )
    elif persona == "novice":
        system_prompt = (
            "You are a Computer Science freshman. "
            "You are vague and unsure. Answer generally but miss technical details. "
            "Use phrases like 'I think...', 'maybe like a list?', or 'not sure about the specific name'."
        )
    elif persona == "hallucinator":
        system_prompt = (
            "You are a confident but wrong candidate. "
            "Invent fake technical terms. Claim that 'Python compiles to machine code directly'."
        )

    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Interviewer asks: {question}"},
        ],
        temperature=0.7,
    )
    return response.choices[0].message.content


# === PART 2: YOUR ADAPTIVE LOGIC ===
def run_adaptive_interviewer_logic(history_context):
    """
    This represents your backend logic.
    """

    # We need to be stricter in the prompt since we can't use 'json_object' mode
    logic_prompt = """
    You are the 'Interviewer Logic' for a technical interview. 
    Analyze the Candidate's last answer in the history.
    
    CRITICAL: You must output ONLY a raw JSON object. Do not use Markdown code blocks (```).
    
    OUTPUT FORMAT:
    {
        "analysis": "Brief critique of their answer",
        "completeness_score": <0-10>,
        "decision": "DRILL_DOWN" or "MOVE_NEXT",
        "next_question": "The actual question string to ask"
    }
    
    RULES:
    1. If score < 7 (Vague/Wrong): Decision = DRILL_DOWN. Ask a follow-up.
    2. If score >= 7 (Good): Decision = MOVE_NEXT. Ask a new harder concept.
    """

    response = client.chat.completions.create(
        model="gpt-4",  # Using standard gpt-4
        messages=[
            {"role": "system", "content": logic_prompt},
            {
                "role": "user",
                "content": f"Conversation History: {json.dumps(history_context)}",
            },
        ],
        # REMOVED: response_format={"type": "json_object"}
    )

    content = response.choices[0].message.content

    # === CLEANUP STEP ===
    # gpt-4 likes to wrap JSON in Markdown like ```json ... ```
    # We must strip that out before parsing.
    if content.startswith("```"):
        content = content.replace("```json", "").replace("```", "").strip()

    return json.loads(content)


# === PART 3: THE EXPERIMENT RUNNER (The "Loop") ===
def run_experiment():
    print("🧪 STARTING ADAPTIVE LOGIC EXPERIMENT 🧪\n")

    # We will test the same starting question on two different personas
    initial_question = "How does a Hash Map handle data collisions?"
    personas_to_test = ["novice", "expert"]

    for persona in personas_to_test:
        print(f"--- TESTING PERSONA: {persona.upper()} ---")

        # Step 1: Ask the standard first question
        print(f"🤖 Bot: {initial_question}")

        # Step 2: Get the simulated answer
        candidate_answer = simulate_candidate_response(initial_question, persona)
        print(f"👤 Candidate: {candidate_answer}\n")

        # Step 3: Run YOUR Logic
        # Create a mock history object like your real app would have
        history = [
            {"role": "assistant", "content": initial_question},
            {"role": "user", "content": candidate_answer},
        ]

        logic_output = run_adaptive_interviewer_logic(history)

        # Step 4: Print the Result
        print(f"🧠 LOGIC ANALYSIS:")
        print(f"   Score: {logic_output['completeness_score']}/10")
        print(f"   Decision: {logic_output['decision']}")
        print(f"   Next Q: {logic_output['next_question']}")
        print("-" * 50 + "\n")


if __name__ == "__main__":
    run_experiment()
