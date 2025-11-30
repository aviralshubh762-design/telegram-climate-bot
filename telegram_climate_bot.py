import os
import logging
import asyncio
import argparse
from typing import Optional, Tuple
import random
import re

from dotenv import load_dotenv
from climate_qa import find_answer, CLIMATE_QA_DATABASE

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# Optional bot owner id (restricts who can toggle OpenAI via Telegram commands)
BOT_OWNER_ID = os.getenv("BOT_OWNER_ID")

# runtime toggle to enable/disable OpenAI usage without editing .env
# default will be set in `main()` based on CLI flags or presence of API key
USE_OPENAI = False

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)


def _openai_available() -> bool:
    return bool(OPENAI_API_KEY) and bool(USE_OPENAI)


def _make_system_prompt() -> str:
    return (
        "You are a helpful, factual assistant specialized in climate change. "
        "Give concise, source-aware answers, suggest actions users can take, and provide links when useful. "
        "If the user asks for opinions, explain trade-offs and cite reputable sources. Keep answers friendly and non-judgmental."
    )


async def generate_response(user_text: str) -> str:
    """Generate a reply using OpenAI if available; otherwise return a fallback reply or Q&A answer."""
    if _openai_available():
        try:
            from openai import OpenAI

            client = OpenAI(api_key=OPENAI_API_KEY)

            system_prompt = _make_system_prompt()

            def _call_openai():
                response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_text},
                    ],
                    max_tokens=400,
                    temperature=0.6,
                )
                return response.choices[0].message.content.strip()

            resp = await asyncio.to_thread(_call_openai)
            return resp
        except Exception as e:
            logger.exception("OpenAI request failed: %s", str(e))
            # Fall back to Q&A database
            qa_answer = find_answer(user_text)
            if qa_answer:
                return qa_answer
            return (
                "Sorry, I couldn't reach the AI service just now. "
                "Here's a short answer: Climate change is driven primarily by greenhouse gas emissions from fossil fuel use and deforestation. "
                "Reduce emissions, support renewables, and learn more at https://climate.nasa.gov/"
            )

    # Fallback: Check Q&A database first
    user_lower = (user_text or "").strip().lower()
    
    # Try to find a matching answer in the climate Q&A database
    qa_answer = find_answer(user_text)
    if qa_answer:
        logger.info("Found Q&A match for: %s", user_text[:50])
        return qa_answer

    # Expanded fallback replies: greetings, FAQs, small talk, and pointers
    # Greetings and small talk
    greetings = ("hi", "hello", "hey", "hiya", "yo")
    if any(user_lower == g or user_lower.startswith(g + " ") for g in greetings):
        return random.choice(
            [
                "Hi — Jarvis here. Ask me about climate change or how to reduce your footprint.",
                "Hello! Jarvis here. Try: 'What causes climate change?'",
                "Hey! Jarvis here — I can answer climate questions, suggest actions, or calculate footprints with /carbon.",
            ]
        )

    if user_lower in ("how are you", "how r you", "how are u"):
        return random.choice(["I'm a bot — ready to help!", "Doing great — let's talk climate."])

    if "who are" in user_lower or "who r" in user_lower or user_lower in ("who are you", "who r u"):
        return random.choice(
            [
                "I'm Climate Bot — I answer questions about climate change and practical actions to help.",
                "Climate Bot here: I provide short explanations, links, and suggestions to reduce emissions.",
            ]
        )

    if "thank" in user_lower or "thanks" in user_lower:
        return random.choice(["You're welcome!", "Happy to help — ask another question anytime."])

    # Quick sources
    if any(k in user_lower for k in ("source", "sources", "link", "where can i read", "read more")):
        return (
            "Reliable sources: NASA Climate (https://climate.nasa.gov/), IPCC reports (https://www.ipcc.ch/), and NOAA (https://www.noaa.gov/climate)."
        )

    # FAQ-style intents
    if any(kw in user_lower for kw in ("cause of climate change", "what causes", "why is the climate changing", "what causes climate")):
        return (
            "Climate change is primarily driven by greenhouse gas emissions from burning fossil fuels and land-use changes like deforestation. These gases trap heat and alter climate patterns."
        )

    if any(kw in user_lower for kw in ("impact", "impacts", "effects", "sea level", "heat wave", "flood", "drought")):
        return (
            "Impacts include rising temperatures, more frequent heatwaves, sea-level rise, changing precipitation patterns, and increased extreme weather risk. Vulnerable communities are often hardest hit."
        )

    if any(kw in user_lower for kw in ("how to reduce", "how can i help", "what can i do", "actions")):
        return random.choice([
            "You can reduce your footprint by choosing public transport, cycling, eating less red meat, improving home energy efficiency, and supporting clean energy.",
            "Practical steps: reduce car travel, choose energy-efficient appliances, cut food waste, and support policies for clean energy. Small changes add up."
        ])

    if "carbon footprint" in user_lower or any(kw in user_lower for kw in ("footprint", "my emissions", "calculate my")):
        return (
            "A carbon footprint measures greenhouse gas emissions you are responsible for. Use /carbon to walk through a short questionnaire and get an estimate."
        )

    if any(kw in user_lower for kw in ("renewable", "solar", "wind", "hydro", "renewables")):
        return (
            "Renewable energy (solar, wind, hydro) generates electricity with much lower emissions than fossil fuels. They are key to decarbonizing energy systems."
        )

    if any(kw in user_lower for kw in ("paris agreement", "paris accord", "paris")):
        return (
            "The Paris Agreement is an international treaty to limit global warming to well below 2°C, pursuing efforts for 1.5°C, through national commitments to cut emissions."
        )

    if "joke" in user_lower or "tell me a joke" in user_lower:
        return random.choice([
            "Why did the solar panel go to school? To get a little brighter!",
            "Why don't scientists trust atoms about climate? Because they make up everything — except the evidence for warming!",
        ])

    # Short, helpful default prompt to guide users
    return (
        "I can answer common climate questions, suggest practical actions, provide reputable sources, or calculate your footprint with /carbon. "
        "Try: 'What causes climate change?' or 'How can I reduce my emissions?'"
    )


async def start(update, context) -> None:
    await update.message.reply_text(
        "Hi — I'm Jarvis, your Climate Bot. Ask me about climate change, mitigation, or resources. Type /help for details."
    )


async def help_command(update, context) -> None:
    await update.message.reply_text(
        "I'm Jarvis, your Climate Bot. I can answer questions about climate science, mitigation, and actions you can take. "
        "If you want more detailed AI-generated explanations, set the OPENAI_API_KEY environment variable."
    )


async def climate_command(update, context) -> None:
    """Reply with a short climate summary or use provided arguments for a specific question."""
    user_text = " ".join(context.args).strip() if context.args else "What is climate change?"
    await update.message.chat.send_action("typing")
    reply = await generate_response(user_text)
    await update.message.reply_text(reply)


async def search_command(update, context) -> None:
    """Perform a Google search and return the search URL."""
    logger.info("search_command invoked by user %s, args=%s", update.effective_user.id if update.effective_user else None, context.args)
    query = " ".join(context.args).strip()
    if not query:
        await update.message.reply_text("Please provide a search query. Usage: /search <your query>")
        return
    search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    await update.message.reply_text(f"Here's your Google search: {search_url}")


async def handle_message(update, context) -> None:
    user_text = update.message.text or ""
    await update.message.chat.send_action("typing")
    reply = await generate_response(user_text)
    await update.message.reply_text(reply)


async def openai_on(update, context) -> None:
    """Enable OpenAI usage at runtime. Restricted to owner if BOT_OWNER_ID set."""
    global USE_OPENAI
    user = update.effective_user
    if BOT_OWNER_ID and str(user.id) != str(BOT_OWNER_ID):
        await update.message.reply_text("You are not authorized to change OpenAI settings.")
        return
    USE_OPENAI = True
    await update.message.reply_text("OpenAI integration enabled.")


async def openai_off(update, context) -> None:
    """Disable OpenAI usage at runtime. Restricted to owner if BOT_OWNER_ID set."""
    global USE_OPENAI
    user = update.effective_user
    if BOT_OWNER_ID and str(user.id) != str(BOT_OWNER_ID):
        await update.message.reply_text("You are not authorized to change OpenAI settings.")
        return
    USE_OPENAI = False
    await update.message.reply_text("OpenAI integration disabled. Using fallback responses.")


async def openai_status(update, context) -> None:
    status = "enabled" if _openai_available() else "disabled"
    msg = f"OpenAI is currently {status}."
    if OPENAI_API_KEY and not USE_OPENAI:
        msg += " (API key present but runtime toggle is off.)"
    await update.message.reply_text(msg)


def _capabilities_text() -> str:
    """Return a user-friendly list of things the bot can answer or do."""
    lines = [
        "I'm Jarvis, your Climate Bot. I can help with the following types of questions and commands:",
        "- General climate questions (e.g. 'What causes climate change?')",
        "- Short summaries and explanations: use `/climate <your question>`",
        "- Interactive carbon footprint calculator: `/carbon` (walks through questions)",
        "- Quick inline footprint parsing: `/carbon_parse driving 50 km, flights 800 km`",
        "- Take a climate quiz: `/quiz` (20 multiple-choice questions)",
        "- Toggle AI responses (owner only): `/openai_on`, `/openai_off`, `/openai_status`",
        "- Ask free-text questions and I'll reply with a short answer or use AI if enabled.",
        "Try typing one of the commands above, or ask: 'What causes climate change?'",
    ]
    return "\n".join(lines)


async def types_command(update, context) -> None:
    """Reply with a list of answerable question types and available commands."""
    await update.message.reply_text(_capabilities_text())


async def phrase_capabilities_handler(update, context) -> None:
    """Reply when the user asks in natural language what they can ask the bot."""
    logger.info("Detected capabilities-question phrase from user %s", update.effective_user.id if update.effective_user else None)
    await update.message.reply_text(_capabilities_text())


def _parse_activities(text: str) -> dict:
    """Parse a free-text description of activities into numeric metrics.

    Supported recognitions (case-insensitive):
    - driving / car: kilometers (km) or miles (mi)
    - flight / flights / plane: kilometers (km) or miles (mi)
    - beef / meat: number of meals
    - electricity / kwh: kWh
    - bus / train: kilometers (km)

    Returns a dict with keys: driving_km, flight_km, beef_meals, electricity_kwh, public_km
    Values default to 0 if not present.
    """
    s = (text or "").lower()
    out = {
        "driving_km": 0.0,
        "flight_km": 0.0,
        "beef_meals": 0.0,
        "electricity_kwh": 0.0,
        "public_km": 0.0,
    }

    # helpers
    def find_value(synonyms, units=('km','mi','kwh','meals','meal')):
        for syn in synonyms:
            # patterns like 'driving 100 km' or 'driving:100km' or 'driving=100'
            m = re.search(rf"{syn}\s*[:=]?\s*(\d+(?:\.\d+)?)\s*({'|'.join(units)})?", s)
            if m:
                val = float(m.group(1))
                unit = (m.group(2) or '').strip()
                return val, unit
        return None, None

    # driving / car
    val, unit = find_value(['driving','drive','car'])
    if val is not None:
        if unit.startswith('mi'):
            val = val * 1.60934
        out['driving_km'] = val

    # flights
    val, unit = find_value(['flight','flights','plane'])
    if val is not None:
        if unit.startswith('mi'):
            val = val * 1.60934
        out['flight_km'] = val

    # beef meals
    val, unit = find_value(['beef','meat','beef_meals'], units=('meals','meal',''))
    if val is not None:
        out['beef_meals'] = val

    # electricity
    val, unit = find_value(['electricity','power','kwh'], units=('kwh',''))
    if val is not None:
        out['electricity_kwh'] = val

    # public transport (bus/train)
    val, unit = find_value(['bus','train','public transport','public_transport'])
    if val is not None:
        if unit.startswith('mi'):
            val = val * 1.60934
        out['public_km'] = val

    return out


def _calculate_footprint(metrics: dict) -> tuple:
    """Calculate emissions (kg CO2e) from metrics dict and return (breakdown, total_kg)."""
    # Emission factors (approximate averages)
    ef = {
        'driving_kg_per_km': 0.192,      # average car
        'flight_kg_per_km': 0.254,       # per passenger-km
        'beef_kg_per_meal': 5.0,         # per beef meal (approx)
        'electricity_kg_per_kwh': 0.475, # grid average
        'public_kg_per_km': 0.05,        # bus/train per passenger-km
    }

    breakdown = {}
    driving = metrics.get('driving_km', 0.0)
    flight = metrics.get('flight_km', 0.0)
    beef = metrics.get('beef_meals', 0.0)
    elec = metrics.get('electricity_kwh', 0.0)
    public = metrics.get('public_km', 0.0)

    breakdown['driving_kg'] = driving * ef['driving_kg_per_km']
    breakdown['flight_kg'] = flight * ef['flight_kg_per_km']
    breakdown['beef_kg'] = beef * ef['beef_kg_per_meal']
    breakdown['electricity_kg'] = elec * ef['electricity_kg_per_kwh']
    breakdown['public_kg'] = public * ef['public_kg_per_km']

    total = sum(breakdown.values())
    return breakdown, total


async def carbon_command(update, context) -> None:
    """Calculate carbon footprint from provided arguments or sample text.

    Usage examples:
    - `/carbon driving 100 km, flights 1000 km, beef 3 meals, electricity 200 kWh`
    - `/carbon driving=50km beef=2 meals`
    If no arguments are given, the bot will reply with usage guidance.
    """
    logger.info("Received inline /carbon from user %s: %s", update.effective_user.id if update.effective_user else None, update.message.text)
    text = ' '.join(context.args) if context.args else (update.message.text or '')

    # If user only typed '/carbon' with no details, provide instructions
    if not context.args and text.strip().lower() == '/carbon':
        await update.message.reply_text(
            "To calculate your footprint, send `/carbon` followed by activities.\n"
            "Examples:\n"
            "`/carbon driving 120 km, flights 800 km, beef 3 meals, electricity 250 kWh`\n"
            "Or just type: 'driving 50 km, beef 2 meals'"
        )
        return

    # Remove leading command if present
    text = re.sub(r'^/carbon\s*', '', text, flags=re.IGNORECASE).strip()
    metrics = _parse_activities(text)
    breakdown, total = _calculate_footprint(metrics)

    lines = ["Estimated emissions (approx):"]
    if metrics.get('driving_km'):
        lines.append(f"- Driving: {metrics['driving_km']:.1f} km → {breakdown['driving_kg']:.1f} kg CO2e")
    if metrics.get('flight_km'):
        lines.append(f"- Flights: {metrics['flight_km']:.1f} km → {breakdown['flight_kg']:.1f} kg CO2e")
    if metrics.get('beef_meals'):
        lines.append(f"- Beef: {metrics['beef_meals']:.1f} meals → {breakdown['beef_kg']:.1f} kg CO2e")
    if metrics.get('electricity_kwh'):
        lines.append(f"- Electricity: {metrics['electricity_kwh']:.1f} kWh → {breakdown['electricity_kg']:.1f} kg CO2e")
    if metrics.get('public_km'):
        lines.append(f"- Public transport: {metrics['public_km']:.1f} km → {breakdown['public_kg']:.1f} kg CO2e")

    lines.append(f"Total: {total:.1f} kg CO2e ({total/1000:.3f} tCO2e)")
    lines.append("Note: These are approximate estimates using typical emission factors.")

    await update.message.reply_text('\n'.join(lines))


# Conversational carbon calculator using ConversationHandler
DRIVING, FLIGHT, BEEF, ELECTRICITY, PUBLIC = range(5)

# Quiz state
QUIZ_QUESTION = 100

# 20 multiple-choice climate questions
QUIZ_QUESTIONS = [
    {
        "q": "What is the main greenhouse gas responsible for recent global warming?",
        "opts": ["Carbon dioxide (CO2)", "Oxygen (O2)", "Nitrogen (N2)", "Helium (He)"],
        "a": 0,
    },
    {"q": "Which human activity produces the most CO2 emissions?",
     "opts": ["Deforestation", "Agriculture", "Burning fossil fuels", "Waste incineration"], "a": 2},
    {"q": "What international agreement aims to limit global warming to well below 2°C?",
     "opts": ["Kyoto Protocol", "Paris Agreement", "Montreal Protocol", "Geneva Convention"], "a": 1},
    {"q": "Which sector is a major source of methane emissions?",
     "opts": ["Transportation", "Energy production", "Agriculture (livestock)", "Forestry"], "a": 2},
    {"q": "Which renewable energy source uses sunlight to generate electricity?",
     "opts": ["Wind", "Solar", "Hydro", "Geothermal"], "a": 1},
    {"q": "What does 'carbon footprint' measure?",
     "opts": ["Energy usage only", "Greenhouse gas emissions associated with activities", "Number of trees planted", "Air quality index"], "a": 1},
    {"q": "Which gas do trees absorb from the atmosphere?",
     "opts": ["Methane", "Ozone", "Carbon dioxide", "Nitrous oxide"], "a": 2},
    {"q": "Which effect describes the trapping of heat by greenhouse gases?",
     "opts": ["Albedo effect", "Greenhouse effect", "Coriolis effect", "El Niño"], "a": 1},
    {"q": "Which of these is a consequence of global warming?",
     "opts": ["Lower sea levels", "Decreased storms", "More frequent heatwaves", "Colder global temperatures"], "a": 2},
    {"q": "What is a practical household action to reduce emissions?",
     "opts": ["Keeping windows open in winter", "Using energy-efficient lightbulbs", "Driving more often", "Buying single-use plastics"], "a": 1},
    {"q": "Which food typically has higher emissions per kilogram?",
     "opts": ["Beef", "Lentils", "Potatoes", "Tofu"], "a": 0},
    {"q": "Which transport choice generally has the lowest emissions per passenger-km?",
     "opts": ["Private car (single occupant)", "Domestic flight", "Bicycle", "Motorbike"], "a": 2},
    {"q": "Which organization provides major assessment reports on climate science?",
     "opts": ["WHO", "IPCC", "UNICEF", "IMF"], "a": 1},
    {"q": "What does 'adaptation' in climate context mean?",
     "opts": ["Reducing emissions", "Adjusting to actual or expected climate changes", "Stopping all industry", "Planting only non-native species"], "a": 1},
    {"q": "Which practice helps remove CO2 from the atmosphere?",
     "opts": ["Afforestation (planting trees)", "Increased coal use", "Desertification", "Ocean acidification"], "a": 0},
    {"q": "Which renewable is intermittent and depends on wind availability?",
     "opts": ["Solar", "Hydro", "Wind", "Geothermal"], "a": 2},
    {"q": "Which sector can be decarbonized using electric vehicles?",
     "opts": ["Aviation", "Shipping", "Road transport", "Heavy industry"], "a": 2},
    {"q": "What is 'net-zero' emissions?",
     "opts": ["Emitting zero CO2 immediately", "Balancing emitted and removed greenhouse gases", "Only using renewable energy", "Outlawing cars"], "a": 1},
    {"q": "Which action can individuals take to reduce food-related emissions?",
     "opts": ["Eat more processed food", "Reduce meat consumption", "Increase food waste", "Buy more packaged goods"], "a": 1},
    {"q": "What does 'mitigation' mean in climate policy?",
     "opts": ["Actions to reduce greenhouse gas emissions", "Adapting to floods", "Building seawalls only", "Monitoring weather"], "a": 0},
]

def _format_question(idx: int) -> str:
    q = QUIZ_QUESTIONS[idx]
    lines = [f"Question {idx+1}/20: {q['q']}"]
    opt_labels = ['A', 'B', 'C', 'D']
    for i, opt in enumerate(q['opts']):
        lines.append(f"{opt_labels[i]}. {opt}")
    lines.append("\nReply with A, B, C or D. Or send /quit to stop the quiz.")
    return '\n'.join(lines)


async def quiz_start(update, context) -> int:
    logger.info("User %s started quiz", update.effective_user.id if update.effective_user else None)
    context.user_data['quiz_index'] = 0
    context.user_data['quiz_score'] = 0
    # send first question with reply keyboard A-D
    from telegram import ReplyKeyboardMarkup
    keyboard = [['A', 'B'], ['C', 'D']]
    await update.message.reply_text(_format_question(0), reply_markup=ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True))
    return QUIZ_QUESTION


async def quiz_answer(update, context) -> int:
    user = update.effective_user
    text = (update.message.text or '').strip().upper()
    logger.info("Quiz answer from user %s: %s", user.id if user else None, text)
    if text == '/QUIT' or text == 'QUIT':
        return await quiz_quit(update, context)

    idx = context.user_data.get('quiz_index', 0)
    score = context.user_data.get('quiz_score', 0)
    if idx >= len(QUIZ_QUESTIONS):
        await update.message.reply_text("Quiz already finished.")
        return -1

    label_to_index = {'A': 0, 'B': 1, 'C': 2, 'D': 3}
    if text not in label_to_index:
        await update.message.reply_text("Please reply with A, B, C, or D (or /quit to stop).")
        return QUIZ_QUESTION

    chosen = label_to_index[text]
    correct = QUIZ_QUESTIONS[idx]['a']
    if chosen == correct:
        context.user_data['quiz_score'] = score + 1
        await update.message.reply_text(random.choice(["Correct! Well done.", "Nice! That's right."]))
    else:
        correct_label = ['A', 'B', 'C', 'D'][correct]
        correct_text = QUIZ_QUESTIONS[idx]['opts'][correct]
        await update.message.reply_text(f"Incorrect. The correct answer was {correct_label}: {correct_text}.")

    # next question
    idx += 1
    context.user_data['quiz_index'] = idx
    if idx >= len(QUIZ_QUESTIONS):
        final_score = context.user_data.get('quiz_score', 0)
        await update.message.reply_text(f"Quiz complete — your score: {final_score}/20.", reply_markup=None)
        context.user_data.pop('quiz_index', None)
        context.user_data.pop('quiz_score', None)
        from telegram import ReplyKeyboardRemove
        await update.message.reply_text("Thanks for playing!", reply_markup=ReplyKeyboardRemove())
        return -1

    from telegram import ReplyKeyboardMarkup
    keyboard = [['A', 'B'], ['C', 'D']]
    await update.message.reply_text(_format_question(idx), reply_markup=ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True))
    return QUIZ_QUESTION


async def quiz_quit(update, context) -> int:
    final_score = context.user_data.get('quiz_score', 0)
    idx = context.user_data.get('quiz_index', 0)
    await update.message.reply_text(f"Quiz stopped. Your score so far: {final_score}/{idx}.")
    context.user_data.pop('quiz_index', None)
    context.user_data.pop('quiz_score', None)
    from telegram import ReplyKeyboardRemove
    await update.message.reply_text("Quiz exited.", reply_markup=ReplyKeyboardRemove())
    return -1


def _parse_number_unit(text: str) -> Tuple[float, str]:
    """Parse a single numeric value with optional unit (e.g., '50 km' or '30mi')."""
    if not text:
        return 0.0, ''
    t = text.strip().lower()
    if t in ('skip', 'none', '0'):
        return 0.0, ''
    m = re.search(r"(\d+(?:\.\d+)?)\s*(km|mi|kwh|meals|meal)?", t)
    if m:
        val = float(m.group(1))
        unit = (m.group(2) or '').strip()
        return val, unit
    # fallback: try to parse a bare number
    try:
        return float(t), ''
    except Exception:
        return 0.0, ''


async def carbon_start(update, context) -> int:
    """Entry point for interactive carbon questionnaire."""
    logger.info("Starting interactive carbon questionnaire for user %s", update.effective_user.id if update.effective_user else None)
    context.user_data['carbon_metrics'] = {
        'driving_km': 0.0,
        'flight_km': 0.0,
        'beef_meals': 0.0,
        'electricity_kwh': 0.0,
        'public_km': 0.0,
    }
    await update.message.reply_text(
        "Let's calculate your carbon footprint. For each question, reply with a number and unit when relevant (e.g. '50 km' or '30 mi'), or type 'skip' to leave it out.\n\n"
        "First: How many kilometers did you drive recently? (or enter miles with 'mi')"
    )
    return DRIVING


async def carbon_driving(update, context) -> int:
    logger.info("carbon_driving: user %s reply: %s", update.effective_user.id if update.effective_user else None, update.message.text)
    val, unit = _parse_number_unit(update.message.text)
    if unit.startswith('mi'):
        val = val * 1.60934
    context.user_data['carbon_metrics']['driving_km'] = val
    await update.message.reply_text("How many kilometers did you fly (total passenger km)? (or 'skip')")
    return FLIGHT


async def carbon_flight(update, context) -> int:
    logger.info("carbon_flight: user %s reply: %s", update.effective_user.id if update.effective_user else None, update.message.text)
    val, unit = _parse_number_unit(update.message.text)
    if unit.startswith('mi'):
        val = val * 1.60934
    context.user_data['carbon_metrics']['flight_km'] = val
    await update.message.reply_text("How many beef meals did you have? (enter a number or 'skip')")
    return BEEF


async def carbon_beef(update, context) -> int:
    logger.info("carbon_beef: user %s reply: %s", update.effective_user.id if update.effective_user else None, update.message.text)
    val, unit = _parse_number_unit(update.message.text)
    context.user_data['carbon_metrics']['beef_meals'] = val
    await update.message.reply_text("How many kWh of electricity did you use? (or 'skip')")
    return ELECTRICITY


async def carbon_electricity(update, context) -> int:
    logger.info("carbon_electricity: user %s reply: %s", update.effective_user.id if update.effective_user else None, update.message.text)
    val, unit = _parse_number_unit(update.message.text)
    context.user_data['carbon_metrics']['electricity_kwh'] = val
    await update.message.reply_text("How many kilometers did you travel by public transport (bus/train)? (or 'skip')")
    return PUBLIC


async def carbon_public(update, context) -> int:
    logger.info("carbon_public: user %s reply: %s", update.effective_user.id if update.effective_user else None, update.message.text)
    val, unit = _parse_number_unit(update.message.text)
    if unit.startswith('mi'):
        val = val * 1.60934
    context.user_data['carbon_metrics']['public_km'] = val

    metrics = context.user_data.get('carbon_metrics', {})
    breakdown, total = _calculate_footprint(metrics)

    lines = ["Estimated emissions (approx):"]
    if metrics.get('driving_km'):
        lines.append(f"- Driving: {metrics['driving_km']:.1f} km → {breakdown['driving_kg']:.1f} kg CO2e")
    if metrics.get('flight_km'):
        lines.append(f"- Flights: {metrics['flight_km']:.1f} km → {breakdown['flight_kg']:.1f} kg CO2e")
    if metrics.get('beef_meals'):
        lines.append(f"- Beef: {metrics['beef_meals']:.1f} meals → {breakdown['beef_kg']:.1f} kg CO2e")
    if metrics.get('electricity_kwh'):
        lines.append(f"- Electricity: {metrics['electricity_kwh']:.1f} kWh → {breakdown['electricity_kg']:.1f} kg CO2e")
    if metrics.get('public_km'):
        lines.append(f"- Public transport: {metrics['public_km']:.1f} km → {breakdown['public_kg']:.1f} kg CO2e")

    lines.append(f"Total: {total:.1f} kg CO2e ({total/1000:.3f} tCO2e)")
    lines.append("Note: These are approximate estimates using typical emission factors.")

    await update.message.reply_text('\n'.join(lines))
    context.user_data.pop('carbon_metrics', None)
    return -1


async def carbon_cancel(update, context) -> int:
    logger.info("carbon_cancel by user %s", update.effective_user.id if update.effective_user else None)
    context.user_data.pop('carbon_metrics', None)
    await update.message.reply_text("Carbon calculation cancelled.")
    return -1


async def climate_command(update, context) -> None:
    """Reply with a short climate summary or use provided arguments for a specific question."""
    logger.info("climate_command invoked by user %s, args=%s", update.effective_user.id if update.effective_user else None, context.args)
    user_text = " ".join(context.args).strip() if context.args else "What is climate change?"
    await update.message.chat.send_action("typing")
    reply = await generate_response(user_text)
    await update.message.reply_text(reply)


def main() -> None:
    global USE_OPENAI

    parser = argparse.ArgumentParser(description="Telegram Climate Bot")
    parser.add_argument("--enable-openai", dest="enable_openai", action="store_true", help="Enable OpenAI at startup")
    parser.add_argument("--disable-openai", dest="disable_openai", action="store_true", help="Disable OpenAI at startup")
    args, _ = parser.parse_known_args()

    # Determine initial USE_OPENAI value: CLI flags take precedence, otherwise enable if key present
    if args.enable_openai:
        USE_OPENAI = True
    elif args.disable_openai:
        USE_OPENAI = False
    else:
        USE_OPENAI = bool(OPENAI_API_KEY)

    if not TELEGRAM_TOKEN:
        print("Error: set the TELEGRAM_BOT_TOKEN environment variable.")
        return

    # Deferred import of telegram to keep startup errors clearer
    try:
        from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ConversationHandler
    except Exception as e:
        logger.exception("telegram package missing or failed to load")
        raise

    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("search", search_command))
    app.add_handler(CommandHandler("openai_on", openai_on))
    app.add_handler(CommandHandler("openai_off", openai_off))
    app.add_handler(CommandHandler("openai_status", openai_status))
    # Register both quick-parsing `/carbon` and the interactive conversation `/carbon`
    # Interactive conversation (preferred):
    conv = ConversationHandler(
        entry_points=[CommandHandler('carbon', carbon_start)],
        states={
            DRIVING: [MessageHandler(filters.TEXT & ~filters.COMMAND, carbon_driving)],
            FLIGHT: [MessageHandler(filters.TEXT & ~filters.COMMAND, carbon_flight)],
            BEEF: [MessageHandler(filters.TEXT & ~filters.COMMAND, carbon_beef)],
            ELECTRICITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, carbon_electricity)],
            PUBLIC: [MessageHandler(filters.TEXT & ~filters.COMMAND, carbon_public)],
        },
        fallbacks=[CommandHandler('cancel', carbon_cancel)],
        allow_reentry=True,
    )
    app.add_handler(conv)
    # Also keep the one-line parsing `/carbon` behaviour for users who provide all details inline
    app.add_handler(CommandHandler("carbon_parse", carbon_command))
    # Climate quick-answer command
    app.add_handler(CommandHandler("climate", climate_command))
    # Quiz: 20-question multiple-choice
    from telegram.ext import ConversationHandler as _CH
    quiz_conv = _CH(
        entry_points=[CommandHandler('quiz', quiz_start)],
        states={QUIZ_QUESTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, quiz_answer)]},
        fallbacks=[CommandHandler('quit', quiz_quit), CommandHandler('cancel', quiz_quit)],
    )
    app.add_handler(quiz_conv)

    # Capabilities / types command and phrase detection
    app.add_handler(CommandHandler('types', types_command))
    app.add_handler(CommandHandler('capabilities', types_command))
    # Detect common user phrases asking what they can ask
    capability_regex = re.compile(r"\b(what can i ask|what questions can i ask|what type of question|what types of questions|what can you do|what do you do)\b", re.IGNORECASE)
    app.add_handler(MessageHandler(filters.Regex(capability_regex) & ~filters.COMMAND, phrase_capabilities_handler))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Starting Telegram climate bot")
    app.run_polling()


if __name__ == "__main__":
    main()
