from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from core.engine import get_full_profile, calculate_compatibility
from core.vedic_engine import generate_kundali_data

app = FastAPI(title="Astrology & Numerology API")

# API Endpoints
@app.get("/api/profile/{birth_date}")
async def get_user_profile(birth_date: str):
    """
    Returns advanced Astrology, Chinese Zodiac, and Numerology data for a birth date.
    Accepts formats: YYYYMMDD, YYYY-MM-DD, DD/MM/YYYY.
    """
    res = get_full_profile(birth_date)
    if res["status"] == "error":
        raise HTTPException(status_code=400, detail=res["error"])
    return res

@app.get("/api/compatibility/{date1}/{date2}")
async def get_compatibility(date1: str, date2: str):
    """
    Calculates compatibility between two dates.
    Accepts formats: YYYYMMDD, YYYY-MM-DD, DD/MM/YYYY.
    """
    res = calculate_compatibility(date1, date2)
    if res["status"] == "error":
        raise HTTPException(status_code=400, detail=res["error"])
    return res

@app.get("/api/kundali")
async def get_kundali(
    date: str = Query(..., description="Birth date in YYYY-MM-DD format"),
    time: str = Query(..., description="Birth time in HH:MM format"),
    lat: float = Query(..., description="Latitude of birth location"),
    lon: float = Query(..., description="Longitude of birth location"),
    tz: float = Query(..., description="Timezone offset in hours (e.g. +5.5)")
):
    """
    Calculates Hindu Vedic Kundali: sidereal positions, Nakshatra details, and North Indian chart placements.
    """
    res = generate_kundali_data(date, time, lat, lon, tz)
    if res["status"] == "error":
        raise HTTPException(status_code=400, detail=res["error"])
    return res

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Serve Index Page
@app.get("/")
def read_root():
    return FileResponse("static/index.html")