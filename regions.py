# regions.py
from dataclasses import dataclass
from typing import Dict

@dataclass
class RegionData:
    name: str
    coefficient: float  # Коэффициент к базовой стоимости
    land_price_per_sotka: int  # Цена сотки земли в рублях
    description: str
    climate_features: str
    recommended_materials: str

# Данные по регионам России (цены на 2026 год)
REGIONS: Dict[str, RegionData] = {
    "moscow": RegionData(
        name="Москва и Московская область",
        coefficient=1.8,  # Самый дорогой регион
        land_price_per_sotka=350000,
        description="Центральный регион с развитой инфраструктурой. Высокий спрос на недвижимость.",
        climate_features="Умеренно-континентальный климат. Холодная зима, теплое лето.",
        recommended_materials="Утепленный газобетон D400-D500, кирпич, утеплитель 150-200 мм"
    ),
    "spb": RegionData(
        name="Санкт-Петербург и Ленинградская область",
        coefficient=1.6,
        land_price_per_sotka=280000,
        description="Северная столица, высокая влажность, развитая инфраструктура.",
        climate_features="Морской климат, высокая влажность, частые осадки.",
        recommended_materials="Влагостойкие материалы, усиленная гидроизоляция, газобетон + облицовка"
    ),
    "central": RegionData(
        name="Центральный регион (Тверь, Ярославль, Владимир и др.)",
        coefficient=1.3,
        land_price_per_sotka=150000,
        description="Развивающиеся области вокруг столицы, хорошая транспортная доступность.",
        climate_features="Умеренно-континентальный климат.",
        recommended_materials="Газобетон, керамический блок, каркасное строительство"
    ),
    "south": RegionData(
        name="Южный регион (Краснодар, Ростов, Крым)",
        coefficient=1.2,
        land_price_per_sotka=200000,
        description="Теплый климат, сезонное проживание, развитый туризм.",
        climate_features="Субтропики на побережье, жаркое лето, мягкая зима.",
        recommended_materials="Меньше утеплителя, акцент на вентиляцию, керамика, газобетон"
    ),
    "volga": RegionData(
        name="Поволжье (Казань, Самара, Нижний Новгород)",
        coefficient=1.1,
        land_price_per_sotka=120000,
        description="Промышленный регион, хорошая логистика, развитое строительство.",
        climate_features="Континентальный климат, холодная зима, жаркое лето.",
        recommended_materials="Газобетон D500, кирпич, утеплитель 150 мм"
    ),
    "ural": RegionData(
        name="Урал (Екатеринбург, Челябинск, Пермь)",
        coefficient=1.15,
        land_price_per_sotka=110000,
        description="Суровый климат, развитая промышленность, местные стройматериалы.",
        climate_features="Резко-континентальный климат, холодная зима до -30°C.",
        recommended_materials="Усиленное утепление 200-250 мм, качественная вентиляция"
    ),
    "siberia": RegionData(
        name="Сибирь (Новосибирск, Омск, Красноярск)",
        coefficient=1.25,
        land_price_per_sotka=90000,
        description="Обширная территория, холодный климат, местные стройматериалы.",
        climate_features="Суровая зима до -40°C, короткое лето, вечная мерзлота местами.",
        recommended_materials="Максимальное утепление 250-300 мм, теплые фундаменты"
    ),
    "far_east": RegionData(
        name="Дальний Восток (Владивосток, Хабаровск)",
        coefficient=1.4,
        land_price_per_sotka=100000,
        description="Удаленный регион, повышенные транспортные расходы.",
        climate_features="Муссонный климат, высокая влажность, сильные ветра.",
        recommended_materials="Ветрозащита, антикоррозийные материалы, утепление 200 мм"
    )
}