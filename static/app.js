document.addEventListener("DOMContentLoaded", () => {
    // --- State Elements ---
    const tabButtons = document.querySelectorAll(".tab-btn");
    const tabContents = document.querySelectorAll(".tab-content");
    const loader = document.getElementById("loader");
    const errorToast = document.getElementById("error-toast");
    const errorMessage = document.getElementById("error-message");

    // --- Tab Switching Logic ---
    tabButtons.forEach(btn => {
        btn.addEventListener("click", () => {
            // Remove active class from buttons & contents
            tabButtons.forEach(b => b.classList.remove("active"));
            tabContents.forEach(c => c.classList.remove("active"));

            // Add active class to selected tab
            btn.classList.add("active");
            const tabId = btn.getAttribute("data-tab");
            const targetContent = document.getElementById(tabId);
            if (targetContent) {
                targetContent.classList.add("active");
            }
        });
    });

    // --- Utility: Loader & Toast Alerts ---
    function showLoader(show) {
        if (show) {
            loader.classList.remove("hidden");
        } else {
            loader.classList.add("hidden");
        }
    }

    function showError(msg) {
        errorMessage.textContent = msg;
        errorToast.classList.remove("hidden");
        setTimeout(() => {
            errorToast.classList.add("hidden");
        }, 5000);
    }

    // --- Mappings for Visual Polish ---
    const ZODIAC_GLYPHS = {
        "Aries": "♈",
        "Taurus": "♉",
        "Gemini": "♊",
        "Cancer": "♋",
        "Leo": "♌",
        "Virgo": "♍",
        "Libra": "♎",
        "Scorpio": "♏",
        "Sagittarius": "♐",
        "Capricorn": "♑",
        "Aquarius": "♒",
        "Pisces": "♓"
    };

    const CHINESE_ZODIAC_GLYPHS = {
        "Rat": "🐀",
        "Ox": "🐂",
        "Tiger": "🐅",
        "Rabbit": "🐇",
        "Dragon": "🐉",
        "Snake": "🐍",
        "Horse": "🐎",
        "Goat": "🐐",
        "Monkey": "🐒",
        "Rooster": "🐓",
        "Dog": "🐕",
        "Pig": "🐖"
    };

    // --- Form 1: Cast Cosmic Profile ---
    const profileForm = document.getElementById("profile-form");
    const profileResult = document.getElementById("profile-result");

    profileForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const birthDateInput = document.getElementById("birth-date").value;
        if (!birthDateInput) return;

        showLoader(true);
        profileResult.classList.add("hidden");

        try {
            const res = await fetch(`/api/profile/${birthDateInput}`);
            const data = await res.json();

            if (!res.ok) {
                throw new Error(data.detail || "Failed to fetch profile");
            }

            document.getElementById("res-birth-date").textContent = data.formatted_birth_date;
            
            const astro = data.astrology;
            document.getElementById("res-zodiac-glyph").textContent = ZODIAC_GLYPHS[astro.zodiac_sign] || "⭐";
            document.getElementById("res-zodiac-name").textContent = astro.zodiac_sign;
            document.getElementById("res-zodiac-dates").textContent = `(${astro.date_range})`;
            document.getElementById("res-zodiac-desc").textContent = astro.description;
            document.getElementById("res-element").textContent = astro.element;
            document.getElementById("res-ruler").textContent = astro.ruling_planet;
            document.getElementById("res-modality").textContent = astro.modality;

            const strengthsDiv = document.getElementById("res-strengths");
            const weaknessesDiv = document.getElementById("res-weaknesses");
            strengthsDiv.innerHTML = "";
            weaknessesDiv.innerHTML = "";
            astro.strengths.forEach(s => {
                const el = document.createElement("span");
                el.textContent = s;
                strengthsDiv.appendChild(el);
            });
            astro.weaknesses.forEach(w => {
                const el = document.createElement("span");
                el.textContent = w;
                weaknessesDiv.appendChild(el);
            });

            const num = data.numerology;
            document.getElementById("res-lifepath-num").textContent = num.life_path_number;
            document.getElementById("res-lifepath-name").textContent = num.life_path_name;
            document.getElementById("res-lifepath-desc").textContent = num.life_path_description;
            document.getElementById("res-birthday-num").textContent = num.birth_day_number;
            document.getElementById("res-attitude-num").textContent = num.attitude_number;
            document.getElementById("res-personal-year").textContent = num.personal_year_number;
            document.getElementById("res-py-year").textContent = num.current_calendar_year;
            document.getElementById("res-personal-year-desc").textContent = num.personal_year_description;

            const cz = data.chinese_zodiac;
            document.getElementById("res-cz-glyph").textContent = CHINESE_ZODIAC_GLYPHS[cz.name] || "🐉";
            document.getElementById("res-cz-name").textContent = `${cz.name} (${cz.sign})`;
            document.getElementById("res-cz-element").textContent = cz.element;
            document.getElementById("res-cz-desc").textContent = cz.description;

            const czTraits = document.getElementById("res-cz-traits");
            czTraits.innerHTML = "";
            cz.traits.forEach(t => {
                const el = document.createElement("span");
                el.textContent = t;
                czTraits.appendChild(el);
            });

            document.getElementById("res-lucky-nums").textContent = astro.lucky_numbers.join(", ");
            document.getElementById("res-lucky-colors").textContent = astro.lucky_colors.join(", ");
            document.getElementById("res-gemstone").textContent = astro.gemstone;
            document.getElementById("res-flower").textContent = astro.flower;

            profileResult.classList.remove("hidden");
            profileResult.scrollIntoView({ behavior: 'smooth', block: 'start' });
        } catch (err) {
            showError(err.message);
        } finally {
            showLoader(false);
        }
    });

    // --- Form 2: Synastry Compatibility ---
    const compatibilityForm = document.getElementById("compatibility-form");
    const compResult = document.getElementById("comp-result");
    const compCircleFill = document.getElementById("res-comp-circle-fill");

    compatibilityForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const date1 = document.getElementById("comp-date1").value;
        const date2 = document.getElementById("comp-date2").value;

        if (!date1 || !date2) return;

        showLoader(true);
        compResult.classList.add("hidden");
        compCircleFill.style.strokeDashoffset = "471";
        document.getElementById("res-comp-astro-fill").style.width = "0%";
        document.getElementById("res-comp-num-fill").style.width = "0%";

        try {
            const res = await fetch(`/api/compatibility/${date1}/${date2}`);
            const data = await res.json();

            if (!res.ok) {
                throw new Error(data.detail || "Failed to calculate compatibility");
            }

            document.getElementById("res-comp-category").textContent = data.match_category;
            document.getElementById("res-comp-score").textContent = data.overall_score;
            document.getElementById("res-comp-desc").textContent = data.description;

            document.getElementById("res-comp-p1-sign").textContent = `${ZODIAC_GLYPHS[data.person1.name]} ${data.person1.name}`;
            document.getElementById("res-comp-p1-details").textContent = `Element: ${data.person1.element} | LP: ${data.person1.life_path}`;
            document.getElementById("res-comp-p2-sign").textContent = `${ZODIAC_GLYPHS[data.person2.name]} ${data.person2.name}`;
            document.getElementById("res-comp-p2-details").textContent = `Element: ${data.person2.element} | LP: ${data.person2.life_path}`;

            document.getElementById("res-comp-astro-pct").textContent = `${data.astrology_harmony}%`;
            document.getElementById("res-comp-num-pct").textContent = `${data.numerology_harmony}%`;

            compResult.classList.remove("hidden");
            compResult.scrollIntoView({ behavior: 'smooth', block: 'start' });

            setTimeout(() => {
                const dashOffset = 471 - (471 * data.overall_score) / 100;
                compCircleFill.style.strokeDashoffset = dashOffset;
                document.getElementById("res-comp-astro-fill").style.width = `${data.astrology_harmony}%`;
                document.getElementById("res-comp-num-fill").style.width = `${data.numerology_harmony}%`;
            }, 100);

        } catch (err) {
            showError(err.message);
        } finally {
            showLoader(false);
        }
    });

    // --- Form 3: Vedic Janma Kundali ---
    const locationSelect = document.getElementById("k-location-select");
    const customLocationDiv = document.getElementById("k-custom-location");
    const kundaliForm = document.getElementById("kundali-form");
    const kundaliResult = document.getElementById("kundali-result");

    // Predefined City database coordinates
    const CITY_COORDINATES = {
        "New Delhi": { lat: 28.6139, lon: 77.2090, tz: 5.5 },
        "Mumbai": { lat: 19.0760, lon: 72.8777, tz: 5.5 },
        "Bengaluru": { lat: 12.9716, lon: 77.5946, tz: 5.5 },
        "Chennai": { lat: 13.0827, lon: 80.2707, tz: 5.5 },
        "Kolkata": { lat: 22.5726, lon: 88.3639, tz: 5.5 },
        "Hyderabad": { lat: 17.3850, lon: 78.4867, tz: 5.5 },
        "Pune": { lat: 18.5204, lon: 73.8567, tz: 5.5 },
        "Ahmedabad": { lat: 23.0225, lon: 72.5714, tz: 5.5 },
        "Jaipur": { lat: 26.9124, lon: 75.7873, tz: 5.5 },
        "London": { lat: 51.5074, lon: -0.1278, tz: 0 },
        "New York": { lat: 40.7128, lon: -74.0060, tz: -5 },
        "San Francisco": { lat: 37.7749, lon: -122.4194, tz: -8 },
        "Sydney": { lat: -33.8688, lon: 151.2093, tz: 10 }
    };

    // Show custom coordinates if "custom" selected
    locationSelect.addEventListener("change", () => {
        if (locationSelect.value === "custom") {
            customLocationDiv.classList.remove("hidden");
            // Set required attributes
            document.getElementById("k-lat").setAttribute("required", "required");
            document.getElementById("k-lon").setAttribute("required", "required");
            document.getElementById("k-tz").setAttribute("required", "required");
        } else {
            customLocationDiv.classList.add("hidden");
            // Remove required attributes
            document.getElementById("k-lat").removeAttribute("required");
            document.getElementById("k-lon").removeAttribute("required");
            document.getElementById("k-tz").removeAttribute("required");
        }
    });

    // Detailed descriptions for Hindu Astrology
    const LAGNA_INTERPRETATIONS = {
        "Mesha (Aries)": "You possess a dynamic, active, and pioneering spirit. Independent and bold, you seek to initiate and lead.",
        "Vrishabha (Taurus)": "Practical, loyal, and artistic. You value comfort, material security, stability, and possess strong determination.",
        "Mithuna (Gemini)": "Intellectually curious, highly communicative, and versatile. You thrive on exchanging ideas and social connections.",
        "Karka (Cancer)": "Deeply emotional, intuitive, and nurturing. Strongly connected to home and family, you possess a protective protective shell.",
        "Simha (Leo)": "Magnanimous, creative, and dramatic. You naturally attract attention, showing generosity and a strong sense of self-respect.",
        "Kanya (Virgo)": "Analytical, detail-oriented, and service-oriented. You seek perfection, order, and are highly helpful and practical.",
        "Tula (Libra)": "Seeking balance, harmony, and relationship. You possess diplomatic skills, artistic taste, and value fairness.",
        "Vrishchika (Scorpio)": "Intense, mysterious, and deeply intuitive. You seek profound truth, possessing massive willpower and magnetic energy.",
        "Dhanu (Sagittarius)": "Optimistic, philosophical, and freedom-loving. A natural explorer seeking wisdom, truth, and adventure in life.",
        "Makara (Capricorn)": "Disciplined, patient, and highly ambitious. You are a steady climber who values structure, duty, and long-term planning.",
        "Kumbha (Aquarius)": "Innovative, humanitarian, and highly independent. You are ahead of your time, valuing original concepts and social reform.",
        "Meena (Pisces)": "Compassionate, highly imaginative, and spiritual. You possess a gentle and intuitive nature, dissolving boundaries to connect with others."
    };

    const NAKSHATRA_THEMES = {
        "Ashwini": "represents swiftness, vitality, and healing. You possess a pioneering spirit and a desire to initiate things rapidly.",
        "Bharani": "symbolizes transformation, passion, and bearing struggles. You have strong creative impulses and high moral responsibility.",
        "Krittika": "associated with fire, purification, and sharpness. You are direct, critical, and have a highly protective and bright intellect.",
        "Rohini": "represents beauty, artistry, and growth. You are charming, family-oriented, and highly creative with a refined aesthetic taste.",
        "Mrigashira": "signifies seeking, curiosity, and travel. You possess a restless mind, a gentle heart, and love exploring new domains.",
        "Ardra": "represents intensity, storm, and breakthrough. You have the ability to navigate emotional crises and emerge spiritually transformed.",
        "Punarvasu": "means renewal, return of light, and hope. You are optimistic, benevolent, and have a deeply nurturing and spiritual nature.",
        "Pushya": "is considered the most auspicious Nakshatra, symbolizing nourishment and spiritual growth. You are helpful, structured, and wise.",
        "Ashlesha": "associated with the serpent power, representing deep insight, intuition, and protective instincts. You are enigmatic and sharp.",
        "Magha": "represents royalty, heritage, and respect for ancestors. You possess leadership traits, self-respect, and value traditional duties.",
        "Purva Phalguni": "symbolizes relaxation, creative play, and love. You are charismatic, artistic, and seek luxury and romantic harmony.",
        "Uttara Phalguni": "represents friendship, help, and stable relationships. You are dependable, generous, and seek societal service.",
        "Hasta": "associated with craftsmanship, calculation, and healing. You have clever hands, intellectual capacity, and are highly practical.",
        "Chitra": "represents the cosmic builder, creativity, and beauty. You are artistic, design-oriented, and appreciate structure and aesthetics.",
        "Swati": "symbolizes the wind, independence, and flexibility. You are highly adaptable, independent, and seek mental and physical freedom.",
        "Vishakha": "associated with intense focus, goals, and triumph. You are determined, ambitious, and work relentlessly for your aims.",
        "Anuradha": "symbolizes friendship, networking, and cooperation. You have the capacity to build bridges and maintain loyal relationships.",
        "Jyeshtha": "represents maturity, eldership, and mystical wisdom. You have natural leadership, strong intellect, and can handle massive power.",
        "Mula": "symbolizes root, origin, and investigation. You seek the core truth of things, dismantling illusions to discover truth.",
        "Purva Ashadha": "represents invincibility, declaration of truth, and victory. You are confident, expressive, and seek large-scale goals.",
        "Uttara Ashadha": "symbolizes final victory, goodness, and service. You are patient, deeply committed to moral values, and respected.",
        "Shravana": "associated with listening, learning, and oral traditions. You possess a receptive mind, respect knowledge, and are highly helpful.",
        "Dhanishta": "represents wealth, music, and rhythm in life. You have a sense of timing, structural organizational skills, and ambition.",
        "Shatabhisha": "represents a hundred healers, mystery, and cosmic order. You have a deep, philosophical mind, and interests in wellness or science.",
        "Purva Bhadrapada": "associated with dedication, passion, and intense ideals. You have a rich spiritual potential and strong convictions.",
        "Uttara Bhadrapada": "represents patience, stability, and deep meditation. You are wise, compassionate, reliable, and spiritually inclined.",
        "Revati": "symbolizes safe journeys, nourishment, and completion. You are compassionate, elegant, gentle, and highly supportive of others."
    };

    kundaliForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        
        const date = document.getElementById("k-date").value;
        const time = document.getElementById("k-time").value;
        const locType = locationSelect.value;
        
        let lat, lon, tz;
        if (locType === "custom") {
            lat = parseFloat(document.getElementById("k-lat").value);
            lon = parseFloat(document.getElementById("k-lon").value);
            tz = parseFloat(document.getElementById("k-tz").value);
        } else {
            const coords = CITY_COORDINATES[locType];
            lat = coords.lat;
            lon = coords.lon;
            tz = coords.tz;
        }

        if (!date || !time) return;

        showLoader(true);
        kundaliResult.classList.add("hidden");

        try {
            // Fetch Kundali API
            const url = `/api/kundali?date=${date}&time=${time}&lat=${lat}&lon=${lon}&tz=${tz}`;
            const res = await fetch(url);
            const data = await res.json();

            if (!res.ok) {
                throw new Error(data.detail || "Failed to calculate Kundali");
            }

            // Populate Metadata
            document.getElementById("res-k-metadata").textContent = `${data.local_time} | ${data.timezone} | ${data.coordinates}`;
            document.getElementById("res-k-ayanamsa").textContent = `${data.ayanamsa_dms} (Lahiri)`;

            // Map chart houses – use SHORT rashi names
            const chart = data.chart;
            for (let h = 1; h <= 12; h++) {
                document.getElementById(`sign-h${h}`).textContent = chart.houses_signs_names[h] || chart.houses_signs[h];
                document.getElementById(`planets-h${h}`).textContent = chart.houses_planets[h] || "";
            }

            // Populate Major Vedic Elements
            const lagna = data.bodies.Lagna;
            const moon  = data.bodies.Moon;
            const sun   = data.bodies.Sun;

            document.getElementById("res-k-lagna-val").textContent   = `${lagna.rashi} ${lagna.degree_formatted}`;
            document.getElementById("res-k-sun-val").textContent     = `${sun.rashi} ${sun.degree_formatted}`;
            document.getElementById("res-k-rashi-val").textContent   = `${moon.rashi} ${moon.degree_formatted}`;
            document.getElementById("res-k-nak-val").textContent     = `${moon.nakshatra} (Pada ${moon.pada})`;
            document.getElementById("res-k-nak-ruler").textContent   = moon.ruler;
            document.getElementById("res-k-nak-deity").textContent   = moon.deity;

            // Interpretation paragraph
            const lagnaText = LAGNA_INTERPRETATIONS[lagna.rashi] || "";
            const nakText   = NAKSHATRA_THEMES[moon.nakshatra]   || "";
            const interpretation = (
                `Your Ascendant (Lagna) is <strong>${lagna.rashi}</strong>. ${lagnaText} ` +
                `Your Moon Sign (Rashi), the emotional core, is <strong>${moon.rashi}</strong>. ` +
                `You were born under <strong>${moon.nakshatra} Nakshatra</strong> (Pada ${moon.pada}), ` +
                `ruled by <strong>${moon.ruler}</strong> and presided by <strong>${moon.deity}</strong>. ` +
                `This nakshatra ${nakText}`
            );
            document.getElementById("res-k-interpretation").innerHTML = interpretation;

            // Planetary longitudes table
            const tableBody = document.getElementById("res-k-table-body");
            tableBody.innerHTML = "";
            const bodyKeys = ["Lagna", "Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"];
            bodyKeys.forEach(key => {
                const body = data.bodies[key];
                const tr   = document.createElement("tr");
                tr.innerHTML = `
                    <td>${body.name}</td>
                    <td>${body.formatted_longitude}</td>
                    <td>${body.rashi}</td>
                    <td>${body.degree_formatted}</td>
                    <td>${body.nakshatra} (Pada ${body.pada})</td>
                    <td>${body.ruler}</td>
                `;
                tableBody.appendChild(tr);
            });

            // Vimshottari Dasha table
            const dashaBody = document.getElementById("res-k-dasha-body");
            if (dashaBody && data.dashas) {
                dashaBody.innerHTML = "";
                data.dashas.forEach(d => {
                    const tr = document.createElement("tr");
                    if (d.is_current) tr.classList.add("dasha-current");
                    tr.innerHTML = `
                        <td>${d.is_current ? '<span class="current-badge">▶ NOW</span> ' : ''}${d.lord}</td>
                        <td>${d.years} yrs</td>
                        <td>${d.start}</td>
                        <td>${d.end}</td>
                    `;
                    dashaBody.appendChild(tr);
                });
            }

            // Reveal result
            kundaliResult.classList.remove("hidden");
            kundaliResult.scrollIntoView({ behavior: 'smooth', block: 'start' });

        } catch (err) {
            showError(err.message);
        } finally {
            showLoader(false);
        }
    });
});
