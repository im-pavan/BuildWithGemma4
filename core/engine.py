import datetime
import re
from typing import Dict, Any, List

# Numerology Life Path Number Meanings
LIFE_PATH_MEANINGS = {
    1: {
        "name": "The Leader",
        "description": "Independent, creative, ambitious, and proactive. Natural leaders who carve their own path and thrive under self-direction."
    },
    2: {
        "name": "The Peacemaker",
        "description": "Intuitive, cooperative, diplomatic, and sensitive. Seek harmony, balance, and partnership in all aspects of life."
    },
    3: {
        "name": "The Communicator",
        "description": "Expressive, artistic, social, and optimistic. Possess vibrant creative energy and a love for self-expression and connection."
    },
    4: {
        "name": "The Builder",
        "description": "Practical, disciplined, orderly, and dependable. Valued for a strong work ethic, focus, and ability to build stable foundations."
    },
    5: {
        "name": "The Adventurer",
        "description": "Freedom-loving, versatile, adaptable, and curious. Thrive on change, travel, variety, and experiencing life to the fullest."
    },
    6: {
        "name": "The Nurturer",
        "description": "Responsible, compassionate, loving, and supportive. Family-oriented, dedicated to service, and creating harmony in the home."
    },
    7: {
        "name": "The Seeker",
        "description": "Analytical, intellectual, spiritual, and introspective. Natural truth-seekers who look for deeper meaning and wisdom."
    },
    8: {
        "name": "The Powerhouse",
        "description": "Ambitious, goal-oriented, authoritative, and realistic. Associated with material success, executive ability, and balance of power."
    },
    9: {
        "name": "The Humanitarian",
        "description": "Generous, idealistic, compassionate, and creative. Motivated by helping others and contributing to the global community."
    },
    11: {
        "name": "The Intuitive Messenger (Master Number)",
        "description": "Highly intuitive, idealistic, and inspirational. Act as a bridge between the spiritual and material worlds, possessing great spiritual insight."
    },
    22: {
        "name": "The Master Builder (Master Number)",
        "description": "Possess the potential to turn grand dreams into reality through practical, large-scale, and disciplined action."
    },
    33: {
        "name": "The Master Teacher (Master Number)",
        "description": "Focused on spiritual uplifting, unconditional love, service, and guiding others towards enlightenment and healing."
    }
}

# Personal Year Number Descriptions
PERSONAL_YEAR_DESCRIPTIONS = {
    1: "A year of new beginnings, fresh starts, and launching new projects. Take action, show courage, and establish your independence.",
    2: "A year of patience, cooperation, partnerships, and building relationships. Focus on balance, diplomacy, and gradual growth.",
    3: "A year of self-expression, creativity, socializing, and communication. Live joyfully, expand your circles, and express your talents.",
    4: "A year of hard work, building foundations, discipline, and organization. Pay attention to detail and build security.",
    5: "A year of change, freedom, travel, adaptability, and unexpected opportunities. Embrace transition and expand your horizons.",
    6: "A year of responsibility, family, home, service to others, and nurturing relationships. Focus on domestic harmony and healing.",
    7: "A year of introspection, spiritual study, analysis, resting, and seeking inner truth. Look inward and develop wisdom.",
    8: "A year of personal power, material harvest, career advancement, and financial focus. Express your leadership and business sense.",
    9: "A year of completion, letting go, cleaning house, humanitarian service, and preparing for a new 9-year cycle."
}

# Astrology Zodiac Sign Data (Enriched with lucky elements)
ZODIAC_DATA = [
    {
        "name": "Aries",
        "start_month": 3, "start_day": 21,
        "end_month": 4, "end_day": 19,
        "element": "Fire",
        "ruling_planet": "Mars",
        "modality": "Cardinal",
        "strengths": ["Courageous", "Determined", "Confident", "Enthusiastic", "Honest"],
        "weaknesses": ["Impatient", "Moody", "Short-tempered", "Impulsive"],
        "lucky_numbers": [1, 8, 17],
        "lucky_colors": ["Red", "Scarlet"],
        "gemstone": "Diamond",
        "flower": "Honeysuckle",
        "description": "Aries is the first sign of the zodiac, representing new beginnings, energy, and initiation. They are passionate pioneers who love to lead and take action."
    },
    {
        "name": "Taurus",
        "start_month": 4, "start_day": 20,
        "end_month": 5, "end_day": 20,
        "element": "Earth",
        "ruling_planet": "Venus",
        "modality": "Fixed",
        "strengths": ["Reliable", "Patient", "Practical", "Devoted", "Stable"],
        "weaknesses": ["Stubborn", "Possessive", "Uncompromising"],
        "lucky_numbers": [2, 6, 15],
        "lucky_colors": ["Green", "Pink"],
        "gemstone": "Emerald",
        "flower": "Rose",
        "description": "Taurus is grounded, patient, and deeply connected to the material world. They appreciate beauty, comfort, and sensory pleasures, seeking stability and security."
    },
    {
        "name": "Gemini",
        "start_month": 5, "start_day": 21,
        "end_month": 6, "end_day": 20,
        "element": "Air",
        "ruling_planet": "Mercury",
        "modality": "Mutable",
        "strengths": ["Gentle", "Affectionate", "Curious", "Adaptable", "Witty"],
        "weaknesses": ["Nervous", "Inconsistent", "Indecisive"],
        "lucky_numbers": [3, 5, 14],
        "lucky_colors": ["Yellow", "Light Green"],
        "gemstone": "Agate",
        "flower": "Lavender",
        "description": "Gemini represents duality, communication, and intellectual curiosity. They are social butterflies who love exchanging ideas, learning new things, and exploring diverse perspectives."
    },
    {
        "name": "Cancer",
        "start_month": 6, "start_day": 21,
        "end_month": 7, "end_day": 22,
        "element": "Water",
        "ruling_planet": "Moon",
        "modality": "Cardinal",
        "strengths": ["Tenacious", "Highly imaginative", "Loyal", "Sympathetic", "Nurturing"],
        "weaknesses": ["Moody", "Pessimistic", "Suspicious", "Insecure"],
        "lucky_numbers": [2, 7, 20],
        "lucky_colors": ["White", "Silver"],
        "gemstone": "Ruby",
        "flower": "White Rose / Lily",
        "description": "Cancer is deeply intuitive, emotional, and protective. They are closely tied to home and family, possessing a strong nurturing instinct and a rich inner world."
    },
    {
        "name": "Leo",
        "start_month": 7, "start_day": 23,
        "end_month": 8, "end_day": 22,
        "element": "Fire",
        "ruling_planet": "Sun",
        "modality": "Fixed",
        "strengths": ["Creative", "Passionate", "Generous", "Warm-hearted", "Cheerful"],
        "weaknesses": ["Arrogant", "Stubborn", "Self-centered", "Inflexible"],
        "lucky_numbers": [1, 4, 19],
        "lucky_colors": ["Gold", "Orange", "Yellow"],
        "gemstone": "Peridot",
        "flower": "Sunflower",
        "description": "Leo is the natural ruler of the zodiac, radiating warmth, creativity, and confidence. They possess a dramatic flair and desire to express themselves and be appreciated."
    },
    {
        "name": "Virgo",
        "start_month": 8, "start_day": 23,
        "end_month": 9, "end_day": 22,
        "element": "Earth",
        "ruling_planet": "Mercury",
        "modality": "Mutable",
        "strengths": ["Loyal", "Analytical", "Kind", "Hardworking", "Practical"],
        "weaknesses": ["Shyness", "Worry", "Overly critical of self and others"],
        "lucky_numbers": [5, 14, 23],
        "lucky_colors": ["Grey", "Beige", "Pale Yellow"],
        "gemstone": "Sapphire",
        "flower": "Chrysanthemum",
        "description": "Virgo is detail-oriented, analytical, and dedicated to service. They seek order, efficiency, and perfection, possessing a deep sense of responsibility and care."
    },
    {
        "name": "Libra",
        "start_month": 9, "start_day": 23,
        "end_month": 10, "end_day": 22,
        "element": "Air",
        "ruling_planet": "Venus",
        "modality": "Cardinal",
        "strengths": ["Cooperative", "Diplomatic", "Gracious", "Fair-minded", "Social"],
        "weaknesses": ["Indecisive", "Avoids confrontations", "Will carry a grudge"],
        "lucky_numbers": [3, 9, 24],
        "lucky_colors": ["Blue", "Green"],
        "gemstone": "Opal",
        "flower": "Hydrangea",
        "description": "Libra is the sign of balance, harmony, and relationship. They seek justice, equality, and artistic beauty, preferring partnership and cooperation over conflict."
    },
    {
        "name": "Scorpio",
        "start_month": 10, "start_day": 23,
        "end_month": 11, "end_day": 21,
        "element": "Water",
        "ruling_planet": "Pluto",
        "modality": "Fixed",
        "strengths": ["Resourceful", "Brave", "Passionate", "Stubborn", "True friend"],
        "weaknesses": ["Distrusting", "Jealous", "Secretive", "Suspicious"],
        "lucky_numbers": [8, 11, 22],
        "lucky_colors": ["Scarlet", "Rust", "Black"],
        "gemstone": "Topaz",
        "flower": "Geranium",
        "description": "Scorpio is intense, passionate, and deeply psychological. They seek truth, transformation, and profound emotional connection, possessing powerful intuition and magnetism."
    },
    {
        "name": "Sagittarius",
        "start_month": 11, "start_day": 22,
        "end_month": 12, "end_day": 21,
        "element": "Fire",
        "ruling_planet": "Jupiter",
        "modality": "Mutable",
        "strengths": ["Generous", "Idealistic", "Humorous", "Philosophical"],
        "weaknesses": ["Promises more than can deliver", "Impatient", "Blunt"],
        "lucky_numbers": [3, 7, 9, 12],
        "lucky_colors": ["Blue", "Purple"],
        "gemstone": "Turquoise",
        "flower": "Carnation",
        "description": "Sagittarius is the explorer and seeker of wisdom. They love travel, freedom, and philosophy, bringing an optimistic and broad-minded perspective to life."
    },
    {
        "name": "Capricorn",
        "start_month": 12, "start_day": 22,
        "end_month": 1, "end_day": 19,
        "element": "Earth",
        "ruling_planet": "Saturn",
        "modality": "Cardinal",
        "strengths": ["Responsible", "Disciplined", "Self-control", "Persistent"],
        "weaknesses": ["Know-it-all", "Unforgiving", "Condescending", "Pessimistic"],
        "lucky_numbers": [4, 8, 22],
        "lucky_colors": ["Brown", "Black"],
        "gemstone": "Garnet",
        "flower": "Pansy",
        "description": "Capricorn is the builder of systems and structures. They represent duty, ambition, and long-term planning, climbing steadily toward their goals with patience and grit."
    },
    {
        "name": "Aquarius",
        "start_month": 1, "start_day": 20,
        "end_month": 2, "end_day": 18,
        "element": "Air",
        "ruling_planet": "Uranus",
        "modality": "Fixed",
        "strengths": ["Progressive", "Original", "Independent", "Humanitarian"],
        "weaknesses": ["Runs from emotional expression", "Temperamental", "Aloof"],
        "lucky_numbers": [4, 7, 11, 22, 29],
        "lucky_colors": ["Blue", "Grey"],
        "gemstone": "Amethyst",
        "flower": "Orchid",
        "description": "Aquarius is the visionary and reformer. They are highly independent, intellectual, and humanitarian, dedicated to social progress and innovative ideas."
    },
    {
        "name": "Pisces",
        "start_month": 2, "start_day": 19,
        "end_month": 3, "end_day": 20,
        "element": "Water",
        "ruling_planet": "Neptune",
        "modality": "Mutable",
        "strengths": ["Compassionate", "Artistic", "Intuitive", "Gentle", "Wise"],
        "weaknesses": ["Fearful", "Overly trusting", "Sad", "Desire to escape"],
        "lucky_numbers": [3, 9, 12, 15],
        "lucky_colors": ["Mauve", "Sea Green"],
        "gemstone": "Aquamarine",
        "flower": "Water Lily",
        "description": "Pisces is the dreamer and mystic of the zodiac. They are deeply sensitive, empathetic, and creative, often dissolving boundaries to connect with universal consciousness."
    }
]

# Chinese Zodiac Data
CHINESE_ZODIAC_DATA = [
    {"name": "Rat", "sign": "鼠", "traits": ["Quick-witted", "Resourceful", "Versatile", "Kind"], "element": "Water", "description": "People born in the Year of the Rat are clever, quick thinkers, and successful, but content with living a quiet and peaceful life."},
    {"name": "Ox", "sign": "牛", "traits": ["Diligent", "Dependable", "Strong", "Determined"], "element": "Earth", "description": "Oxen are known for diligence, dependability, strength, and determination. Having an honest nature, Oxen are strongly patriotic, have ideals and ambitions."},
    {"name": "Tiger", "sign": "虎", "traits": ["Brave", "Confident", "Competitive", "Unpredictable"], "element": "Wood", "description": "Tigers are courageous and active people who love a good challenge and adventure in life."},
    {"name": "Rabbit", "sign": "兔", "traits": ["Quiet", "Elegant", "Kind", "Responsible"], "element": "Wood", "description": "Rabbits tend to be gentle, quiet, elegant, and alert as well as quick, skillful, kind, patient, and very responsible."},
    {"name": "Dragon", "sign": "龙", "traits": ["Confident", "Intelligent", "Enthusiastic", "Powerful"], "element": "Earth", "description": "Dragons are powerful, independent-minded individuals who are energetic, enthusiastic, and highly confident."},
    {"name": "Snake", "sign": "蛇", "traits": ["Enigmatic", "Intelligent", "Wise", "Intuitive"], "element": "Fire", "description": "In Chinese culture, the Snake is the most enigmatic animal. People born in a Year of the Snake are supposed to be the most intuitive."},
    {"name": "Horse", "sign": "马", "traits": ["Animated", "Active", "Energetic", "Independent"], "element": "Fire", "description": "Horses are extremely animated, active, and energetic. They love to be in a crowd and enjoy the spotlight."},
    {"name": "Goat", "sign": "羊", "traits": ["Calm", "Gentle", "Sympathetic", "Creative"], "element": "Earth", "description": "Goats are generally gentle, mild-mannered, shy, stable, sympathetic, amicable, and brimming with a strong sense of kindheartedness."},
    {"name": "Monkey", "sign": "猴", "traits": ["Sharp", "Smart", "Curious", "Mischievous"], "element": "Metal", "description": "Monkeys are magnetic personalities who are mischievous, intelligent, and highly adaptable."},
    {"name": "Rooster", "sign": "鸡", "traits": ["Observant", "Hardworking", "Courageous", "Talented"], "element": "Metal", "description": "Roosters are trustworthy, hardworking, and active people who speak their mind openly."},
    {"name": "Dog", "sign": "狗", "traits": ["Lovely", "Honest", "Prudent", "Loyal"], "element": "Earth", "description": "Dogs are honest and loyal. They are valuable companions, and will do everything for the person they think is valuable."},
    {"name": "Pig", "sign": "猪", "traits": ["Compassionate", "Generous", "Diligent", "Devoted"], "element": "Water", "description": "Pigs are diligent, compassionate, and generous. They have great concentration and once they set a goal, they direct all energy to it."}
]

def clean_date_string(date_str: str) -> datetime.date:
    """Cleans a date string and parses it into a datetime.date object."""
    # Strip whitespace
    clean_str = date_str.strip()
    
    # Format: YYYYMMDD (8 digits)
    if re.match(r"^\d{8}$", clean_str):
        return datetime.datetime.strptime(clean_str, "%Y%m%d").date()
    
    # Format: YYYY-MM-DD or YYYY/MM/DD
    m = re.match(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})$", clean_str)
    if m:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        
    # Format: DD-MM-YYYY or DD/MM/YYYY
    m = re.match(r"^(\d{1,2})[-/](\d{1,2})[-/](\d{4})$", clean_str)
    if m:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        
    raise ValueError("Invalid date format. Accepted formats: YYYYMMDD, YYYY-MM-DD, or DD/MM/YYYY.")

def reduce_number(num: int, allow_master: bool = True) -> int:
    """Reduces a number to a single digit (1-9) or a master number (11, 22, 33)."""
    while num > 9:
        if allow_master and num in {11, 22, 33}:
            return num
        num = sum(int(digit) for digit in str(num))
    return num

def get_numerology_profile(year: int, month: int, day: int) -> Dict[str, Any]:
    """Calculates Life Path, Birth Day, Attitude, and Personal Year numbers with descriptions."""
    r_year = reduce_number(year)
    r_month = reduce_number(month)
    r_day = reduce_number(day)
    
    # Life Path Number
    life_path = reduce_number(r_year + r_month + r_day)
    lp_info = LIFE_PATH_MEANINGS.get(life_path, {"name": "Unknown", "description": "No data available."})
    
    # Birth Day Number (Reduced day of birth)
    birthday_num = reduce_number(day)
    
    # Attitude Number (Month + Day reduced)
    attitude_num = reduce_number(month + day)

    # Personal Year Number for the current calendar year
    curr_year = datetime.datetime.now().year
    personal_year_num = reduce_number(reduce_number(curr_year) + r_month + r_day, allow_master=False)
    personal_year_desc = PERSONAL_YEAR_DESCRIPTIONS.get(personal_year_num, "")
    
    return {
        "life_path_number": life_path,
        "life_path_name": lp_info["name"],
        "life_path_description": lp_info["description"],
        "birth_day_number": birthday_num,
        "attitude_number": attitude_num,
        "personal_year_number": personal_year_num,
        "personal_year_description": personal_year_desc,
        "current_calendar_year": curr_year
    }

def get_astrology_profile(month: int, day: int) -> Dict[str, Any]:
    """Determines the Zodiac sign and returns the astrology profile data."""
    for sign in ZODIAC_DATA:
        s_m, s_d = sign["start_month"], sign["start_day"]
        e_m, e_d = sign["end_month"], sign["end_day"]
        
        if s_m < e_m:
            is_match = (month == s_m and day >= s_d) or (month == e_m and day <= e_d)
        else:
            is_match = (month == s_m and day >= s_d) or (month == e_m and day <= e_d)
            
        if is_match:
            months = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            date_range = f"{months[s_m]} {s_d} - {months[e_m]} {e_d}"
            
            return {
                "zodiac_sign": sign["name"],
                "date_range": date_range,
                "element": sign["element"],
                "ruling_planet": sign["ruling_planet"],
                "modality": sign["modality"],
                "strengths": sign["strengths"],
                "weaknesses": sign["weaknesses"],
                "lucky_numbers": sign["lucky_numbers"],
                "lucky_colors": sign["lucky_colors"],
                "gemstone": sign["gemstone"],
                "flower": sign["flower"],
                "description": sign["description"]
            }
            
    return {
        "zodiac_sign": "Unknown",
        "date_range": "",
        "element": "Unknown",
        "ruling_planet": "Unknown",
        "modality": "Unknown",
        "strengths": [],
        "weaknesses": [],
        "lucky_numbers": [],
        "lucky_colors": [],
        "gemstone": "Unknown",
        "flower": "Unknown",
        "description": "Unable to determine zodiac sign."
    }

def get_chinese_zodiac(year: int) -> Dict[str, Any]:
    """Determines the Chinese Zodiac sign based on birth year."""
    idx = (year - 4) % 12
    return CHINESE_ZODIAC_DATA[idx]

def get_full_profile(birth_date: str) -> Dict[str, Any]:
    """Generates an extensive Astrology, Chinese Zodiac, and Numerology profile."""
    try:
        parsed_date = clean_date_string(birth_date)
        year = parsed_date.year
        month = parsed_date.month
        day = parsed_date.day
        
        numerology = get_numerology_profile(year, month, day)
        astrology = get_astrology_profile(month, day)
        chinese_zodiac = get_chinese_zodiac(year)
        
        return {
            "birth_date": parsed_date.strftime("%Y-%m-%d"),
            "formatted_birth_date": parsed_date.strftime("%B %d, %Y"),
            "numerology": numerology,
            "astrology": astrology,
            "chinese_zodiac": chinese_zodiac,
            "status": "success"
        }
    except Exception as e:
        return {
            "birth_date": birth_date,
            "status": "error",
            "error": str(e)
        }

def calculate_compatibility(date1_str: str, date2_str: str) -> Dict[str, Any]:
    """Computes romantic/friendship compatibility based on astrology elements and numerology numbers."""
    try:
        profile1 = get_full_profile(date1_str)
        profile2 = get_full_profile(date2_str)
        
        if profile1["status"] == "error":
            return {"status": "error", "error": f"First date error: {profile1['error']}"}
        if profile2["status"] == "error":
            return {"status": "error", "error": f"Second date error: {profile2['error']}"}
            
        astro1 = profile1["astrology"]
        astro2 = profile2["astrology"]
        
        num1 = profile1["numerology"]
        num2 = profile2["numerology"]
        
        # 1. Astrological Compatibility (Element-based)
        el1 = astro1["element"]
        el2 = astro2["element"]
        
        # Element pairings score
        element_scores = {
            ("Fire", "Fire"): 85,
            ("Fire", "Air"): 95,
            ("Fire", "Earth"): 65,
            ("Fire", "Water"): 35,
            ("Earth", "Earth"): 80,
            ("Earth", "Water"): 95,
            ("Earth", "Air"): 60,
            ("Air", "Air"): 80,
            ("Air", "Water"): 50,
            ("Water", "Water"): 85
        }
        
        pair = tuple(sorted([el1, el2]))
        astro_score = element_scores.get(pair, 50)
        
        # Modality adjustments (same modality sometimes clashes)
        if astro1["modality"] == astro2["modality"]:
            astro_score -= 5
            
        # Keep score in bounds
        astro_score = max(min(astro_score, 100), 20)
        
        # 2. Numerology Compatibility (Life Path Matching)
        lp1 = num1["life_path_number"]
        lp2 = num2["life_path_number"]
        
        # Core Life Path Compatibility groups
        # Natural Matches:
        # Group A: 1, 5, 7
        # Group B: 2, 4, 8
        # Group C: 3, 6, 9
        # Group D: Master Numbers (11, 22, 33) act like their reduced single digits but with special dynamics
        
        g1 = {1, 5, 7, 11}
        g2 = {2, 4, 8, 22}
        g3 = {3, 6, 9, 33}
        
        def get_group(lp):
            if lp in g1: return "A"
            if lp in g2: return "B"
            if lp in g3: return "C"
            # Fallback (reduce if needed)
            red = reduce_number(lp)
            if red in {1, 5, 7}: return "A"
            if red in {2, 4, 8}: return "B"
            return "C"
            
        group1 = get_group(lp1)
        group2 = get_group(lp2)
        
        if group1 == group2:
            num_score = 95
        elif (group1 == "A" and group2 == "C") or (group1 == "C" and group2 == "A"):
            num_score = 75
        else:
            num_score = 55
            
        # Adjust for special matching pairs
        special_pairs = {
            (1, 9): 90,
            (2, 6): 90,
            (3, 5): 85,
            (4, 7): 85,
            (8, 6): 85
        }
        test_pair = tuple(sorted([reduce_number(lp1), reduce_number(lp2)]))
        if test_pair in special_pairs:
            num_score = special_pairs[test_pair]
            
        # 3. Overall Score (70% Astrology + 30% Numerology)
        overall_score = int(0.7 * astro_score + 0.3 * num_score)
        
        # Dynamic Description
        if overall_score >= 85:
            match_category = "Cosmic Soulmates"
            description = (
                f"An extraordinary connection! The elemental harmony of {astro1['zodiac_sign']} ({el1}) "
                f"and {astro2['zodiac_sign']} ({el2}) creates a natural flow of energy. "
                f"Your Numerology Life Path numbers ({lp1} & {lp2}) resonate deeply, "
                f"pointing towards shared spiritual goals and effortless communication. "
                f"This bond is highly supportive, magnetic, and built to last."
            )
        elif overall_score >= 70:
            match_category = "Harmonious Alliance"
            description = (
                f"A beautiful and balanced match. The connection between your signs combines "
                f"practicality and inspiration. The interaction of {el1} and {el2} elements "
                f"nourishes mutual growth. In Numerology, your life paths suggest a strong "
                f"intellectual and emotional friendship. Focus on celebrating your similarities "
                f"while valuing your distinct perspectives."
            )
        elif overall_score >= 50:
            match_category = "Complimentary Growth"
            description = (
                f"An interesting bond filled with opportunities to learn. The elements of {el1} and {el2} "
                f"do not mix automatically, meaning you both must put in conscious effort to understand "
                f"each other. However, this creates a powerful dynamic where you complete what the other lacks. "
                f"Your Life Paths ({lp1} & {lp2}) indicate different but complementary paces in life."
            )
        else:
            match_category = "Challenging Karma"
            description = (
                f"A connection that demands patience, awareness, and growth. Your elements ({el1} & {el2}) "
                f"can cause friction if not properly understood, leading to occasional emotional misunderstandings. "
                f"Similarly, your Life Paths ({lp1} & {lp2}) operate on highly distinct frequencies. "
                f"By embracing compromise and open dialogue, this relationship can serve as a catalyst "
                f"for significant personal transformation."
            )
            
        return {
            "status": "success",
            "overall_score": overall_score,
            "match_category": match_category,
            "description": description,
            "astrology_harmony": astro_score,
            "numerology_harmony": num_score,
            "person1": {
                "name": astro1["zodiac_sign"],
                "element": el1,
                "life_path": lp1
            },
            "person2": {
                "name": astro2["zodiac_sign"],
                "element": el2,
                "life_path": lp2
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }
