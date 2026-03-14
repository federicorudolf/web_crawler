"""Seed data for Argentine cities and business categories.

Run with: python -m autolanding.db.seed
"""

import logging
import sys

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

CITIES: list[dict] = [
    {"name": "Buenos Aires", "province": "Buenos Aires", "lat": -34.6037, "lng": -58.3816},
    {"name": "Córdoba", "province": "Córdoba", "lat": -31.4201, "lng": -64.1888},
    {"name": "Rosario", "province": "Santa Fe", "lat": -32.9468, "lng": -60.6393},
    {"name": "Mendoza", "province": "Mendoza", "lat": -32.8895, "lng": -68.8458},
    {"name": "San Miguel de Tucumán", "province": "Tucumán", "lat": -26.8083, "lng": -65.2176},
    {"name": "La Plata", "province": "Buenos Aires", "lat": -34.9205, "lng": -57.9536},
    {"name": "Mar del Plata", "province": "Buenos Aires", "lat": -38.0055, "lng": -57.5426},
    {"name": "Salta", "province": "Salta", "lat": -24.7829, "lng": -65.4232},
    {"name": "Santa Fe", "province": "Santa Fe", "lat": -31.6107, "lng": -60.6973},
    {"name": "San Juan", "province": "San Juan", "lat": -31.5375, "lng": -68.5364},
    {"name": "Resistencia", "province": "Chaco", "lat": -27.4513, "lng": -58.9868},
    {"name": "Neuquén", "province": "Neuquén", "lat": -38.9516, "lng": -68.0591},
    {"name": "Santiago del Estero", "province": "Santiago del Estero",
     "lat": -27.7834, "lng": -64.2642},
    {"name": "Corrientes", "province": "Corrientes", "lat": -27.4693, "lng": -58.8306},
    {"name": "Bahía Blanca", "province": "Buenos Aires", "lat": -38.7196, "lng": -62.2724},
    {"name": "Posadas", "province": "Misiones", "lat": -27.3621, "lng": -55.8969},
    {"name": "San Salvador de Jujuy", "province": "Jujuy", "lat": -24.1858, "lng": -65.2995},
    {"name": "Paraná", "province": "Entre Ríos", "lat": -31.7413, "lng": -60.5115},
    {"name": "Formosa", "province": "Formosa", "lat": -26.1775, "lng": -58.1781},
    {"name": "San Luis", "province": "San Luis", "lat": -33.3017, "lng": -66.3378},
]

CATEGORIES: list[str] = [
    "restaurant",
    "dentist",
    "plumber",
    "lawyer",
    "accountant",
    "gym",
    "beauty_salon",
    "real_estate_agency",
    "car_repair",
    "veterinary_care",
    "hotel",
    "bakery",
    "pharmacy",
    "clothing_store",
    "furniture_store",
]


def print_seed_data() -> None:
    logger.info("=== Argentine Cities (%d) ===", len(CITIES))
    for city in CITIES:
        logger.info(
            "  %s, %s  (%.4f, %.4f)", city["name"], city["province"], city["lat"], city["lng"]
        )

    logger.info("")
    logger.info("=== Business Categories (%d) ===", len(CATEGORIES))
    for cat in CATEGORIES:
        logger.info("  %s", cat)


def main() -> None:
    logger.info("AutoLanding seed data loaded successfully.")
    print_seed_data()
    logger.info("")
    logger.info(
        "This seed data is used by the scraper pipeline. "
        "No database rows are inserted — cities and categories are referenced "
        "at query time by the Google Places scraper."
    )


if __name__ == "__main__":
    sys.exit(main() or 0)
