# houses.py
from dataclasses import dataclass
from typing import Dict, List

@dataclass
class HouseData:
    size_sotok: int
    house_area: int  # м²
    bedrooms: int
    bathrooms: int
    floors: int
    description: str
    
    # Базовая стоимость без учета региона (в рублях, 2026)
    base_house_cost: int  # Строительство коробки
    base_interior_cost: int  # Внутренняя отделка
    base_communications: int  # Коммуникации
    base_landscaping: int  # Благоустройство участка
    
    def get_base_total(self) -> int:
        return self.base_house_cost + self.base_interior_cost + self.base_communications + self.base_landscaping

@dataclass
class InteriorType:
    name: str
    description: str
    cost_per_m2: int  # Стоимость отделки за м²
    features: List[str]

# Типы внутренней отделки
INTERIOR_TYPES = {
    "eco": InteriorType(
        name="Эконом (базовая отделка)",
        description="Черновая отделка, минимум затрат, все работы своими руками",
        cost_per_m2=5000,
        features=[
            "Стяжка пола",
            "Штукатурка стен",
            "Электрика в гофре",
            "Простая сантехника",
            "Бюджетные двери"
        ]
    ),
    "standard": InteriorType(
        name="Стандарт (комфорт)",
        description="Готовая отделка под ключ, качественные материалы среднего сегмента",
        cost_per_m2=15000,
        features=[
            "Выравнивание стен",
            "Поклейка обоев или покраска",
            "Ламинат/линолеум",
            "Натяжные потолки",
            "Качественная сантехника",
            "Межкомнатные двери",
            "Встроенная техника"
        ]
    ),
    "premium": InteriorType(
        name="Премиум (дизайнерский ремонт)",
        description="Эксклюзивные материалы, дизайн-проект, авторский надзор",
        cost_per_m2=35000,
        features=[
            "Дизайн-проект",
            "Паркет/керамогранит",
            "Гипсокартонные конструкции",
            "Многоуровневое освещение",
            "Премиальная сантехника",
            "Системы умный дом",
            "Вентиляция и кондиционирование",
            "Авторский декор"
        ]
    )
}

# Данные по домам
HOUSES: Dict[str, HouseData] = {
    "5": HouseData(
        size_sotok=5,
        house_area=90,
        bedrooms=3,
        bathrooms=1,
        floors=1,
        description="Компактный дом для небольшой семьи. Оптимален для молодой пары или семьи с 1 ребенком.",
        base_house_cost=2800000,
        base_interior_cost=0,  # Будет рассчитываться отдельно
        base_communications=1000000,
        base_landscaping=600000
    ),
    "10": HouseData(
        size_sotok=10,
        house_area=135,
        bedrooms=4,
        bathrooms=2,
        floors=2,
        description="Просторный дом для семьи из 3-4 человек. Есть место для гостей и хобби.",
        base_house_cost=5200000,
        base_interior_cost=0,
        base_communications=1500000,
        base_landscaping=900000
    ),
    "15": HouseData(
        size_sotok=15,
        house_area=180,
        bedrooms=5,
        bathrooms=3,
        floors=2,
        description="Дом для большой семьи или тех, кто любит принимать гостей. Все помещения просторные.",
        base_house_cost=7600000,
        base_interior_cost=0,
        base_communications=2000000,
        base_landscaping=1400000
    )
}