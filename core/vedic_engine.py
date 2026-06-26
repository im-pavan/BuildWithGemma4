import math
import datetime
from typing import Dict, Any, List

# ---------------------------------------------------------------------------
# Utility trigonometric helpers (all in degrees)
# ---------------------------------------------------------------------------
def sind(x):
    return math.sin(math.radians(x))

def cosd(x):
    return math.cos(math.radians(x))

def tand(x):
    return math.tan(math.radians(x))

def atan2d(y, x):
    return math.degrees(math.atan2(y, x)) % 360

def normalize(x):
    """Normalize angle to [0, 360)."""
    return x % 360

# ---------------------------------------------------------------------------
# Julian Date
# ---------------------------------------------------------------------------
def get_julian_date(year: int, month: int, day: int, hour: float = 0, minute: float = 0, second: float = 0) -> float:
    """Calculate Julian Date for a UTC date and time (Gregorian calendar)."""
    y, m = year, month
    if m <= 2:
        y -= 1
        m += 12
    A = y // 100
    B = 2 - A + A // 4
    JD = int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + day + B - 1524.5
    JD += (hour + minute / 60.0 + second / 3600.0) / 24.0
    return JD

# ---------------------------------------------------------------------------
# Lahiri Ayanamsa  (IAU 1977 FK5 Precession – Lahiri official)
# The standard formula used by Indian Ephemeris & Nautical Almanac.
# ---------------------------------------------------------------------------
def get_ayanamsa(jd: float) -> float:
    """
    Returns Lahiri (Chitrapaksha) Ayanamsa in degrees for a given Julian Date.
    Formula from the Indian Astronomical Almanac / Lahiri standard.
    """
    T = (jd - 2451545.0) / 36525.0   # Julian centuries from J2000.0
    # Precession of equinoxes (General Precession in Longitude)
    psi = 50.3057981 * T              # arcseconds per century → total arcsec
    # Lahiri base epoch: at J1900.0 (JD 2415020.0), ayanamsa was ~22°27'44.4"
    # But the standard formula gives:
    # Ayanamsa = 23°15'0" at J2000.0 epoch, accumulated from 285 AD (zero-ayanamsa year)
    # Precise computation:
    T0 = (jd - 2415020.0) / 36525.0  # Julian centuries from J1900.0
    ayanamsa = 22.4606944 + (1.396042 + 0.000308 * T0) * T0
    return ayanamsa

# ---------------------------------------------------------------------------
# GMST & LST (proper formula, not the shortcut)
# ---------------------------------------------------------------------------
def get_gmst(jd: float) -> float:
    """
    Greenwich Mean Sidereal Time in degrees for a given Julian Date (UT).
    Using the IAU formula (accurate to ~0.1 second).
    """
    JD0 = math.floor(jd - 0.5) + 0.5   # JD at previous midnight
    H = (jd - JD0) * 24.0               # UT hours
    D = jd - 2451545.0                   # Days from J2000.0
    D0 = JD0 - 2451545.0
    T = D / 36525.0

    # GMST at 0h UT (in seconds of time)
    GMST0 = 6.0 * 3600 + 41.0 * 60 + 50.54841
    GMST0 += 8640184.812866 * T
    GMST0 += 0.093104 * T * T
    GMST0 -= 6.2e-6 * T * T * T

    # Add rotation for UT hours (sidereal rate = 1.00273790935)
    GMST = GMST0 + H * 3600.0 * 1.00273790935

    # Convert seconds → degrees
    return (GMST / 240.0) % 360.0

# ---------------------------------------------------------------------------
# Sun position (ecliptic longitude, Tropical)
# Paul Schlyter formulae – accurate to ~1 arcmin
# ---------------------------------------------------------------------------
def get_sun_position(d: float):
    """
    d = days from J2000.0 (= JD - 2451545.0).
    Returns (tropical_longitude, r_AU, xs, ys, M_sun_deg, w_sun_deg).
    """
    w = normalize(282.9404 + 4.70935e-5 * d)    # longitude of perihelion
    e = 0.016709 - 1.151e-9 * d                  # eccentricity
    M = normalize(356.0470 + 0.9856002585 * d)   # mean anomaly

    # Eccentric anomaly E (one iteration of Newton-Raphson is fine for Sun)
    E_rad = math.radians(M) + e * math.sin(math.radians(M)) * (1.0 + e * math.cos(math.radians(M)))
    E = math.degrees(E_rad)

    xv = math.cos(E_rad) - e
    yv = math.sqrt(1.0 - e * e) * math.sin(E_rad)

    v = atan2d(yv, xv)
    r = math.sqrt(xv * xv + yv * yv)

    lonsun = normalize(v + w)
    xs = r * cosd(lonsun)
    ys = r * sind(lonsun)
    return lonsun, r, xs, ys, M, w

# ---------------------------------------------------------------------------
# Moon position (ecliptic longitude, Tropical) with perturbations
# ---------------------------------------------------------------------------
def get_moon_position(d: float, M_sun: float, w_sun: float):
    """
    Returns (tropical_longitude°, latitude°, true_node_longitude°).
    d = days from J2000.0; M_sun, w_sun from Sun calculation.
    """
    N  = normalize(125.1228 - 0.0529538083 * d)    # long. of ascending node
    i  = 5.1454                                      # inclination
    w  = normalize(318.0634 + 0.1643573223 * d)    # argument of perigee
    a  = 60.2666                                     # semi-major axis (Earth radii)
    e  = 0.054900                                    # eccentricity
    M  = normalize(115.3654 + 13.0649929509 * d)   # mean anomaly

    # Eccentric anomaly (two iterations)
    E0 = M + math.degrees(e) * sind(M) * (1.0 + e * cosd(M))
    E1 = E0 - (E0 - math.degrees(e) * sind(E0) - M) / (1.0 - e * cosd(E0))
    E_rad = math.radians(E1)

    xv = cosd(E1) - e
    yv = math.sqrt(1.0 - e * e) * sind(E1)

    v = atan2d(yv, xv)
    r = a * math.sqrt(xv * xv + yv * yv)

    # Geocentric ecliptic coords (before perturbations)
    long_u = v + w
    xeclip = r * (cosd(N) * cosd(long_u) - sind(N) * sind(long_u) * cosd(i))
    yeclip = r * (sind(N) * cosd(long_u) + cosd(N) * sind(long_u) * cosd(i))
    zeclip = r * sind(long_u) * sind(i)

    lonecl = atan2d(yeclip, xeclip)
    latecl = math.degrees(math.atan2(zeclip, math.sqrt(xeclip**2 + yeclip**2)))

    # Moon arguments
    Ms = M_sun
    Mm = M
    Nm = N
    ws = w_sun
    wm = w
    Ls = normalize(Ms + ws)   # Sun's mean longitude
    Lm = normalize(Mm + wm + Nm)  # Moon's mean longitude

    D  = normalize(Lm - Ls)    # Moon-Sun elongation
    F  = normalize(Lm - Nm)    # Moon-Node

    # Longitude perturbations (degrees)
    d_long = (
        -1.274 * sind(Mm - 2*D)       +  # Evection
         0.658 * sind(2*D)             -  # Variation
         0.186 * sind(Ms)              -  # Annual equation
         0.059 * sind(2*Mm - 2*D)     -
         0.057 * sind(Mm - 2*D + Ms)  +
         0.053 * sind(Mm + 2*D)       +
         0.046 * sind(2*D - Ms)       +
         0.041 * sind(Mm - Ms)        -
         0.035 * sind(D)              -  # Parallactic equation
         0.031 * sind(Mm + Ms)        -
         0.015 * sind(2*F - 2*D)      +
         0.011 * sind(Mm - 4*D)
    )

    # Latitude perturbations
    d_lat = (
        -0.173 * sind(F - 2*D)        -
         0.055 * sind(Mm - F - 2*D)   -
         0.046 * sind(Mm + F - 2*D)   +
         0.033 * sind(F + 2*D)        +
         0.017 * sind(2*Mm + F)
    )

    lonecl = normalize(lonecl + d_long)
    latecl = latecl + d_lat

    # True lunar node (mean node with small correction)
    true_node = normalize(N - 1.274 * sind(Mm - 2*D))

    return lonecl, latecl, true_node

# ---------------------------------------------------------------------------
# Outer & Inner Planet positions (geocentric ecliptic, Tropical)
# ---------------------------------------------------------------------------
def get_planet_position(planet: str, d: float, xs: float, ys: float) -> float:
    """
    Returns tropical geocentric ecliptic longitude for Mercury, Venus, Mars,
    Jupiter, or Saturn using Paul Schlyter's simplified elements.
    d  = days from J2000.0
    xs, ys = Sun's rectangular heliocentric coords (from get_sun_position)
    """
    elements = {
        "Mercury": {
            "N": 48.3313 + 3.24587e-5 * d,
            "i":  7.0047 + 5.00e-8   * d,
            "w": 29.1241 + 1.01444e-5 * d,
            "a": 0.387098,
            "e": 0.205635 + 5.59e-10 * d,
            "M": 168.6562 + 4.0923344368 * d,
        },
        "Venus": {
            "N":  76.6799 + 2.46590e-5 * d,
            "i":   3.3946 + 2.75e-8   * d,
            "w":  54.8910 + 1.38374e-5 * d,
            "a":  0.723330,
            "e":  0.006773 - 1.302e-9 * d,
            "M":  48.0052 + 1.6021302244 * d,
        },
        "Mars": {
            "N":  49.5574 + 2.11081e-5 * d,
            "i":   1.8497 - 1.78e-8   * d,
            "w": 286.5016 + 2.92961e-5 * d,
            "a":  1.523688,
            "e":  0.093405 + 2.516e-9 * d,
            "M":  18.6021 + 0.5240207766 * d,
        },
        "Jupiter": {
            "N": 100.4542 + 2.76854e-5 * d,
            "i":   1.3030 - 1.557e-7  * d,
            "w": 273.8777 + 1.64505e-5 * d,
            "a":  5.20256,
            "e":  0.048498 + 4.469e-9 * d,
            "M":  19.8950 + 0.0830853001 * d,
        },
        "Saturn": {
            "N": 113.6634 + 2.38980e-5 * d,
            "i":   2.4886 - 1.081e-7  * d,
            "w": 339.3939 + 2.97661e-5 * d,
            "a":  9.55475,
            "e":  0.055546 - 9.499e-9 * d,
            "M": 316.9670 + 0.0334442282 * d,
        },
    }

    el = elements[planet]
    N = normalize(el["N"])
    i = el["i"]
    w = normalize(el["w"])
    a = el["a"]
    e = el["e"]
    M = normalize(el["M"])

    # Iterative Eccentric anomaly
    E0 = M + math.degrees(e * sind(M) * (1.0 + e * cosd(M)))
    if e > 0.05:  # Extra Newton-Raphson for higher eccentricity (Mercury, Mars)
        E0 = E0 - (E0 - math.degrees(e * sind(E0)) - M) / (1.0 - e * cosd(E0))
    E = E0

    xv = a * (cosd(E) - e)
    yv = a * (math.sqrt(1.0 - e * e) * sind(E))

    v = atan2d(yv, xv)
    r = math.sqrt(xv * xv + yv * yv)

    # Heliocentric ecliptic coords
    long_u = v + w
    xh = r * (cosd(N) * cosd(long_u) - sind(N) * sind(long_u) * cosd(i))
    yh = r * (sind(N) * cosd(long_u) + cosd(N) * sind(long_u) * cosd(i))
    zh = r * sind(long_u) * sind(i)

    # Geocentric (add Sun's heliocentric position)
    xg = xh + xs
    yg = yh + ys

    return atan2d(yg, xg)

# ---------------------------------------------------------------------------
# Ascendant (Lagna) – proper GMST → LST → Ascendant formula
# ---------------------------------------------------------------------------
def get_lagna(jd: float, lat: float, lon: float) -> float:
    """
    Calculate sidereal time & Tropical Ascendant ecliptic longitude.
    jd  = Julian Date at birth (UT)
    lat = geographic latitude (degrees, north positive)
    lon = geographic longitude (degrees, east positive)
    Returns tropical ecliptic longitude of the Ascendant.
    """
    GMST = get_gmst(jd)                   # degrees
    LST  = normalize(GMST + lon)          # Local Sidereal Time in degrees
    RAMC = LST                            # Right Ascension of Midheaven Cusp

    # Obliquity of ecliptic
    T    = (jd - 2451545.0) / 36525.0
    eps  = 23.439291111 - 0.013004167 * T - 1.638889e-7 * T**2 + 5.036111e-7 * T**3

    # Standard Placidus/Equal-house Ascendant formula
    # Asc = atan2( -cos(LST), sin(LST)*cos(eps) + tan(lat)*sin(eps) )
    Asc = math.degrees(
        math.atan2(
            -cosd(LST),
            sind(LST) * cosd(eps) + tand(lat) * sind(eps)
        )
    )
    return normalize(Asc)

# ---------------------------------------------------------------------------
# Vimshottari Dasha (Mahadasha) Calculation
# ---------------------------------------------------------------------------
# Nakshatra rulerships cycle (120 year Vimshottari)
DASHA_LORDS = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
DASHA_YEARS = [7, 20, 6, 10, 7, 18, 16, 19, 17]
DASHA_TOTAL = 120  # years

def get_vimshottari_dashas(moon_long_sid: float, birth_dt: datetime.datetime) -> list:
    """
    Calculate current and upcoming Vimshottari Mahadashas.
    Returns list of dicts with lord, start, end dates.
    """
    nak_width = 360.0 / 27.0
    nak_idx   = int(moon_long_sid / nak_width) % 27
    # Starting lord = nakshatra's ruling planet
    start_lord_idx = nak_idx % 9
    # Fraction elapsed in current nakshatra
    elapsed_frac = (moon_long_sid % nak_width) / nak_width

    # Years already elapsed in the first dasha at birth
    first_dasha_total = DASHA_YEARS[start_lord_idx]
    elapsed_years = elapsed_frac * first_dasha_total
    remaining_years = first_dasha_total - elapsed_years

    dashas = []
    current_start = birth_dt - datetime.timedelta(days=elapsed_years * 365.25)

    for offset in range(9):
        idx       = (start_lord_idx + offset) % 9
        lord      = DASHA_LORDS[idx]
        years     = DASHA_YEARS[idx]

        if offset == 0:
            # First dasha started in the past
            start = current_start
            end   = birth_dt + datetime.timedelta(days=remaining_years * 365.25)
        else:
            start = dashas[-1]["end_dt"]
            end   = start + datetime.timedelta(days=years * 365.25)

        dashas.append({
            "lord":       lord,
            "years":      years,
            "start":      start.strftime("%d %b %Y"),
            "end":        end.strftime("%d %b %Y"),
            "start_dt":   start,
            "end_dt":     end,
            "is_current": start <= birth_dt <= end if offset == 0 else False
        })

    # Mark the actually current running dasha (relative to today)
    today = datetime.datetime.utcnow()
    for d in dashas:
        d["is_current"] = d["start_dt"] <= today <= d["end_dt"]

    # Strip datetime objects (not JSON-serialisable)
    for d in dashas:
        del d["start_dt"]
        del d["end_dt"]

    return dashas

# ---------------------------------------------------------------------------
# Hindu / Vedic Rashi & Nakshatra tables
# ---------------------------------------------------------------------------
RASHI_NAMES = [
    "Mesha (Aries)", "Vrishabha (Taurus)", "Mithuna (Gemini)", "Karka (Cancer)",
    "Simha (Leo)", "Kanya (Virgo)", "Tula (Libra)", "Vrishchika (Scorpio)",
    "Dhanu (Sagittarius)", "Makara (Capricorn)", "Kumbha (Aquarius)", "Meena (Pisces)"
]

RASHI_SHORT = ["Ari", "Tau", "Gem", "Can", "Leo", "Vir", "Lib", "Sco", "Sag", "Cap", "Aqu", "Pis"]

NAKSHATRAS = [
    {"name": "Ashwini",           "ruler": "Ketu",    "deity": "Ashwini Kumaras"},
    {"name": "Bharani",           "ruler": "Venus",   "deity": "Yama"},
    {"name": "Krittika",          "ruler": "Sun",     "deity": "Agni"},
    {"name": "Rohini",            "ruler": "Moon",    "deity": "Brahma"},
    {"name": "Mrigashira",        "ruler": "Mars",    "deity": "Soma"},
    {"name": "Ardra",             "ruler": "Rahu",    "deity": "Rudra"},
    {"name": "Punarvasu",         "ruler": "Jupiter", "deity": "Aditi"},
    {"name": "Pushya",            "ruler": "Saturn",  "deity": "Brihaspati"},
    {"name": "Ashlesha",          "ruler": "Mercury", "deity": "Sarpas"},
    {"name": "Magha",             "ruler": "Ketu",    "deity": "Pitrus"},
    {"name": "Purva Phalguni",    "ruler": "Venus",   "deity": "Bhaga"},
    {"name": "Uttara Phalguni",   "ruler": "Sun",     "deity": "Aryaman"},
    {"name": "Hasta",             "ruler": "Moon",    "deity": "Savitr"},
    {"name": "Chitra",            "ruler": "Mars",    "deity": "Vishwakarma"},
    {"name": "Swati",             "ruler": "Rahu",    "deity": "Vayu"},
    {"name": "Vishakha",          "ruler": "Jupiter", "deity": "Indra-Agni"},
    {"name": "Anuradha",          "ruler": "Saturn",  "deity": "Mitra"},
    {"name": "Jyeshtha",          "ruler": "Mercury", "deity": "Indra"},
    {"name": "Mula",              "ruler": "Ketu",    "deity": "Nirriti"},
    {"name": "Purva Ashadha",     "ruler": "Venus",   "deity": "Apas"},
    {"name": "Uttara Ashadha",    "ruler": "Sun",     "deity": "Vishwadevas"},
    {"name": "Shravana",          "ruler": "Moon",    "deity": "Vishnu"},
    {"name": "Dhanishta",         "ruler": "Mars",    "deity": "Eight Vasus"},
    {"name": "Shatabhisha",       "ruler": "Rahu",    "deity": "Varuna"},
    {"name": "Purva Bhadrapada",  "ruler": "Jupiter", "deity": "Aja Ekapada"},
    {"name": "Uttara Bhadrapada", "ruler": "Saturn",  "deity": "Ahirbudhnya"},
    {"name": "Revati",            "ruler": "Mercury", "deity": "Pushan"},
]

# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------
def format_dms(deg: float) -> str:
    """Format a longitude float as D° M' S"."""
    deg = deg % 360
    d   = int(deg)
    m_f = (deg - d) * 60
    m   = int(m_f)
    s   = int((m_f - m) * 60)
    return f"{d:03d}° {m:02d}' {s:02d}\""

def get_nakshatra_info(long_deg: float) -> Dict[str, Any]:
    """Nakshatra, pada, ruler, deity for a sidereal longitude (0–360)."""
    long_deg  = long_deg % 360
    nak_width = 360.0 / 27.0
    idx       = min(int(long_deg / nak_width), 26)
    pada_w    = nak_width / 4.0
    rem       = long_deg % nak_width
    pada      = min(int(rem / pada_w) + 1, 4)
    nak       = NAKSHATRAS[idx]
    return {
        "name":  nak["name"],
        "pada":  pada,
        "ruler": nak["ruler"],
        "deity": nak["deity"],
    }

# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------
def generate_kundali_data(
    birth_date_str: str,
    birth_time_str: str,
    lat: float,
    lon: float,
    timezone_offset: float
) -> Dict[str, Any]:
    """
    Calculate Vedic Kundali for the given birth details.

    Parameters
    ----------
    birth_date_str  : "YYYY-MM-DD" (local time)
    birth_time_str  : "HH:MM"      (local time, 24-h)
    lat             : geographic latitude  (decimal degrees, N+)
    lon             : geographic longitude (decimal degrees, E+)
    timezone_offset : hours east of UTC (e.g. 5.5 for IST)

    Returns a dict ready for JSON serialisation.
    """
    try:
        parsed_date = datetime.datetime.strptime(birth_date_str.strip(), "%Y-%m-%d")
        parsed_time = datetime.datetime.strptime(birth_time_str.strip(), "%H:%M")

        local_dt = datetime.datetime(
            parsed_date.year, parsed_date.month, parsed_date.day,
            parsed_time.hour, parsed_time.minute
        )

        # Convert local → UTC
        utc_dt = local_dt - datetime.timedelta(hours=timezone_offset)

        # Julian Date (UT)
        jd = get_julian_date(utc_dt.year, utc_dt.month, utc_dt.day,
                             utc_dt.hour, utc_dt.minute)

        # Days from J2000.0 (Schlyter epoch)
        d = jd - 2451545.0

        # Lahiri Ayanamsa
        ayanamsa = get_ayanamsa(jd)

        # ---------- Planetary positions (Tropical / Sayana) ----------
        sun_long_t, sun_r, xs, ys, M_sun, w_sun = get_sun_position(d)
        moon_long_t, moon_lat_t, true_node_t     = get_moon_position(d, M_sun, w_sun)
        mercury_t = get_planet_position("Mercury", d, xs, ys)
        venus_t   = get_planet_position("Venus",   d, xs, ys)
        mars_t    = get_planet_position("Mars",    d, xs, ys)
        jupiter_t = get_planet_position("Jupiter", d, xs, ys)
        saturn_t  = get_planet_position("Saturn",  d, xs, ys)
        lagna_t   = get_lagna(jd, lat, lon)

        # ---------- Convert Tropical → Sidereal (Nirayana) ----------
        def to_sid(tropical):
            return normalize(tropical - ayanamsa)

        sun_sid     = to_sid(sun_long_t)
        moon_sid    = to_sid(moon_long_t)
        mercury_sid = to_sid(mercury_t)
        venus_sid   = to_sid(venus_t)
        mars_sid    = to_sid(mars_t)
        jupiter_sid = to_sid(jupiter_t)
        saturn_sid  = to_sid(saturn_t)
        lagna_sid   = to_sid(lagna_t)
        rahu_sid    = to_sid(true_node_t)   # North Node (Rahu)
        ketu_sid    = normalize(rahu_sid + 180)  # South Node (Ketu), always 180° opposite

        # ---------- Build per-body detail dict ----------
        def body_details(name: str, long_val: float) -> Dict:
            long_val    = normalize(long_val)
            rashi_idx   = int(long_val / 30) % 12       # 0-indexed
            deg_in_sign = long_val % 30
            nak_info    = get_nakshatra_info(long_val)
            deg_i       = int(deg_in_sign)
            min_i       = int((deg_in_sign - deg_i) * 60)
            return {
                "name":              name,
                "longitude":         round(long_val, 4),
                "formatted_longitude": format_dms(long_val),
                "rashi":             RASHI_NAMES[rashi_idx],
                "rashi_short":       RASHI_SHORT[rashi_idx],
                "rashi_index":       rashi_idx + 1,      # 1-indexed
                "degree_in_rashi":   round(deg_in_sign, 4),
                "degree_formatted":  f"{deg_i}° {min_i:02d}'",
                "nakshatra":         nak_info["name"],
                "pada":              nak_info["pada"],
                "ruler":             nak_info["ruler"],
                "deity":             nak_info["deity"],
            }

        bodies = {
            "Lagna":   body_details("Lagna (Ascendant)", lagna_sid),
            "Sun":     body_details("Sun (Surya)",        sun_sid),
            "Moon":    body_details("Moon (Chandra)",     moon_sid),
            "Mars":    body_details("Mars (Mangal)",      mars_sid),
            "Mercury": body_details("Mercury (Budha)",    mercury_sid),
            "Jupiter": body_details("Jupiter (Guru)",     jupiter_sid),
            "Venus":   body_details("Venus (Shukra)",     venus_sid),
            "Saturn":  body_details("Saturn (Shani)",     saturn_sid),
            "Rahu":    body_details("Rahu (North Node)",  rahu_sid),
            "Ketu":    body_details("Ketu (South Node)",  ketu_sid),
        }

        # ---------- North Indian Chart House Placement ----------
        lagna_sign  = bodies["Lagna"]["rashi_index"]   # 1-indexed Rashi
        houses_signs = {}
        houses_signs_names = {}
        for h in range(1, 13):
            sign_idx = (lagna_sign + h - 2) % 12  # 0-indexed
            houses_signs[h] = sign_idx + 1
            houses_signs_names[h] = RASHI_SHORT[sign_idx]

        # Planet abbreviations
        abbrevs = {
            "Sun": "Su", "Moon": "Mo", "Mars": "Ma", "Mercury": "Me",
            "Jupiter": "Ju", "Venus": "Ve", "Saturn": "Sa", "Rahu": "Ra", "Ketu": "Ke"
        }

        houses_planets = {h: [] for h in range(1, 13)}
        for p_name, p_ab in abbrevs.items():
            p_sign    = bodies[p_name]["rashi_index"]
            house_num = (p_sign - lagna_sign) % 12 + 1
            houses_planets[house_num].append(p_ab)

        # ---------- Vimshottari Dasha ----------
        dashas = get_vimshottari_dashas(moon_sid, local_dt)

        return {
            "status":        "success",
            "julian_date":   round(jd, 4),
            "ayanamsa":      f"{ayanamsa:.4f}°",
            "ayanamsa_dms":  format_dms(ayanamsa),
            "local_time":    local_dt.strftime("%d %b %Y, %H:%M"),
            "utc_time":      utc_dt.strftime("%d %b %Y, %H:%M UTC"),
            "coordinates":   f"Lat {lat:+.4f}° | Lon {lon:+.4f}°",
            "timezone":      f"UTC {'+' if timezone_offset >= 0 else ''}{timezone_offset}",
            "bodies":        bodies,
            "chart": {
                "lagna_sign":       lagna_sign,
                "houses_signs":     houses_signs,
                "houses_signs_names": houses_signs_names,
                "houses_planets":   {h: " ".join(pl) for h, pl in houses_planets.items()},
            },
            "dashas":        dashas,
        }

    except Exception as e:
        import traceback
        return {
            "status": "error",
            "error":  str(e),
            "trace":  traceback.format_exc(),
        }
