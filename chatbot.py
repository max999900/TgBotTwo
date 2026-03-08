# chatbot.py
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types.input_file import BufferedInputFile
import asyncio
import logging
from typing import Dict, Any

from config import IMAGES_PATH, BOT_NAME
from regions import REGIONS
from houses import HOUSES, INTERIOR_TYPES

# Создаем роутер
router = Router()

# Состояния для FSM (Finite State Machine)
class CalculationStates(StatesGroup):
    choosing_region = State()
    choosing_house_size = State()
    choosing_interior = State()
    confirm_calculation = State()

# Временное хранилище данных пользователя
user_data: Dict[int, Dict[str, Any]] = {}

# ================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ==================

def format_price(price: int) -> str:
    """Форматирует цену с пробелами"""
    return f"{price:,}".replace(",", " ")

def calculate_total(region_key: str, house_size: str, interior_type: str) -> Dict[str, int]:
    """
    Рассчитывает полную стоимость с учетом региона и отделки
    Возвращает словарь со всеми составляющими
    """
    region = REGIONS[region_key]
    house = HOUSES[house_size]
    interior = INTERIOR_TYPES[interior_type]
    
    # Стоимость участка
    land_cost = region.land_price_per_sotka * house.size_sotok
    
    # Строительство дома (коробка) с учетом регионального коэффициента
    house_cost = int(house.base_house_cost * region.coefficient)
    
    # Внутренняя отделка
    interior_cost = int(house.house_area * interior.cost_per_m2 * region.coefficient)
    
    # Коммуникации с учетом региона
    communications = int(house.base_communications * region.coefficient)
    
    # Благоустройство
    landscaping = int(house.base_landscaping * region.coefficient)
    
    # Итого
    total = land_cost + house_cost + interior_cost + communications + landscaping
    
    return {
        "land": land_cost,
        "house": house_cost,
        "interior": interior_cost,
        "communications": communications,
        "landscaping": landscaping,
        "total": total,
        "area": house.house_area,
        "bedrooms": house.bedrooms,
        "bathrooms": house.bathrooms,
        "region_name": region.name,
        "house_description": house.description,
        "interior_name": interior.name,
        "interior_features": interior.features
    }

# ================== ОСНОВНЫЕ ОБРАБОТЧИКИ ==================

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    """Обработчик команды /start"""
    # Сбрасываем состояние
    await state.clear()
    
    user_id = message.from_user.id
    user_data[user_id] = {}
    
    welcome_text = (
        f"🏗️ <b>{BOT_NAME}</b>\n\n"
        "Я помогу рассчитать полную стоимость строительства дома в 2026 году "
        "с учетом:\n"
        "✅ Стоимости участка\n"
        "✅ Строительства коробки дома\n"
        "✅ Внутренней отделки (на выбор)\n"
        "✅ Подведения коммуникаций\n"
        "✅ Благоустройства территории\n\n"
        "Расчет производится с учетом региональных коэффициентов и актуальных цен.\n\n"
        "Нажмите кнопку ниже, чтобы начать расчет:"
    )
    
    builder = InlineKeyboardBuilder()
    builder.button(text="🚀 Начать расчет", callback_data="start_calculation")
    builder.button(text="ℹ️ О проекте", callback_data="about")
    builder.button(text="📊 Примеры цен", callback_data="price_examples")
    builder.adjust(1)
    
    await message.answer(welcome_text, reply_markup=builder.as_markup(), parse_mode="HTML")

@router.callback_query(F.data == "about")
async def show_about(callback: CallbackQuery):
    """Информация о проекте"""
    text = (
        "ℹ️ <b>О проекте</b>\n\n"
        "Данный бот создан для предварительного расчета стоимости строительства "
        "частного дома в 2026 году.\n\n"
        "<b>Источники данных:</b>\n"
        "• Цены на строительные материалы (аналитика 2025-2026)\n"
        "• Статистика Росстата по регионам\n"
        "• Данные строительных компаний\n"
        "• Рыночная стоимость земли\n\n"
        "<b>Важно:</b> Все расчеты являются приблизительными. "
        "Для точной сметы обратитесь к строительной организации."
    )
    
    builder = InlineKeyboardBuilder()
    builder.button(text="◀️ В меню", callback_data="back_to_start")
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "price_examples")
async def show_price_examples(callback: CallbackQuery):
    """Примеры цен без привязки к региону"""
    text = (
        "📊 <b>Примерные цены (базовые, без учета региона)</b>\n\n"
        "<b>5 соток (дом 90 м²):</b>\n"
        "• Участок: от 450 000 ₽\n"
        "• Дом (коробка): 2 800 000 ₽\n"
        "• Отделка: от 450 000 ₽\n"
        "• Коммуникации: 1 000 000 ₽\n"
        "• Благоустройство: 600 000 ₽\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "• <b>ИТОГО: от 5 300 000 ₽</b>\n\n"
        
        "<b>10 соток (дом 135 м²):</b>\n"
        "• Участок: от 900 000 ₽\n"
        "• Дом (коробка): 5 200 000 ₽\n"
        "• Отделка: от 675 000 ₽\n"
        "• Коммуникации: 1 500 000 ₽\n"
        "• Благоустройство: 900 000 ₽\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "• <b>ИТОГО: от 9 175 000 ₽</b>\n\n"
        
        "<b>15 соток (дом 180 м²):</b>\n"
        "• Участок: от 1 350 000 ₽\n"
        "• Дом (коробка): 7 600 000 ₽\n"
        "• Отделка: от 900 000 ₽\n"
        "• Коммуникации: 2 000 000 ₽\n"
        "• Благоустройство: 1 400 000 ₽\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "• <b>ИТОГО: от 13 250 000 ₽</b>\n\n"
        "<i>* Цены указаны без учета регионального коэффициента</i>"
    )
    
    builder = InlineKeyboardBuilder()
    builder.button(text="◀️ В меню", callback_data="back_to_start")
    builder.button(text="🚀 Рассчитать мой дом", callback_data="start_calculation")
    builder.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "back_to_start")
async def back_to_start(callback: CallbackQuery, state: FSMContext):
    """Возврат в стартовое меню"""
    await state.clear()
    await cmd_start(callback.message, state)
    await callback.answer()

@router.callback_query(F.data == "start_calculation")
async def start_calculation(callback: CallbackQuery, state: FSMContext):
    """Начало расчета - выбор региона"""
    user_id = callback.from_user.id
    user_data[user_id] = {}
    
    text = (
        "📍 <b>Шаг 1 из 3: Выберите регион</b>\n\n"
        "От выбора региона зависит:\n"
        "• Стоимость земли\n"
        "• Цены на стройматериалы\n"
        "• Сложность строительства (климат)\n"
        "• Рекомендуемые материалы\n\n"
        "Выберите ваш регион из списка:"
    )
    
    builder = InlineKeyboardBuilder()
    
    # Создаем кнопки для всех регионов
    region_buttons = []
    for key, region in REGIONS.items():
        # Используем эмодзи для наглядности
        emoji = "🏛️" if key == "moscow" else "🏙️" if key == "spb" else "🌲" if "siberia" in key else "🏖️" if key == "south" else "🏔️" if key == "ural" else "🌳"
        builder.button(text=f"{emoji} {region.name}", callback_data=f"region_{key}")
    
    builder.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await state.set_state(CalculationStates.choosing_region)
    await callback.answer()

@router.callback_query(CalculationStates.choosing_region, F.data.startswith("region_"))
async def process_region(callback: CallbackQuery, state: FSMContext):
    """Обработка выбора региона"""
    user_id = callback.from_user.id
    region_key = callback.data.replace("region_", "")
    region = REGIONS[region_key]
    
    # Сохраняем регион
    user_data[user_id]["region"] = region_key
    
    # Отправляем информацию о регионе с фото
    text = (
        f"✅ Выбран регион: <b>{region.name}</b>\n\n"
        f"<b>Описание:</b> {region.description}\n"
        f"<b>Климат:</b> {region.climate_features}\n"
        f"<b>Рекомендуемые материалы:</b> {region.recommended_materials}\n"
        f"<b>Стоимость земли:</b> {format_price(region.land_price_per_sotka)} ₽/сотка\n"
        f"<b>Региональный коэффициент:</b> {region.coefficient}\n\n"
        f"🏠 <b>Шаг 2 из 3: Выберите размер участка</b>"
    )
    
    builder = InlineKeyboardBuilder()
    builder.button(text="🏠 5 соток", callback_data="house_5")
    builder.button(text="🏡 10 соток", callback_data="house_10")
    builder.button(text="🏘️ 15 соток", callback_data="house_15")
    builder.button(text="◀️ Назад (выбрать регион)", callback_data="start_calculation")
    builder.adjust(1)
    
    # Пробуем отправить фото региона
    try:
        photo_path = IMAGES_PATH["regions"].get(region_key)
        if photo_path:
            photo = FSInputFile(photo_path)
            await callback.message.answer_photo(
                photo=photo,
                caption=text,
                reply_markup=builder.as_markup(),
                parse_mode="HTML"
            )
            # Удаляем предыдущее сообщение
            await callback.message.delete()
        else:
            await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    except Exception as e:
        logging.error(f"Ошибка при отправке фото: {e}")
        await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    
    await state.set_state(CalculationStates.choosing_house_size)
    await callback.answer()

@router.callback_query(CalculationStates.choosing_house_size, F.data.startswith("house_"))
async def process_house_size(callback: CallbackQuery, state: FSMContext):
    """Обработка выбора размера дома"""
    user_id = callback.from_user.id
    house_size = callback.data.replace("house_", "")
    house = HOUSES[house_size]
    
    # Сохраняем размер дома
    user_data[user_id]["house_size"] = house_size
    
    text = (
        f"✅ Выбран участок: <b>{house_size} соток</b>\n\n"
        f"<b>Характеристики дома:</b>\n"
        f"• Площадь: {house.house_area} м²\n"
        f"• Спальни: {house.bedrooms}\n"
        f"• Санузлы: {house.bathrooms}\n"
        f"• Этажей: {house.floors}\n"
        f"• {house.description}\n\n"
        f"<b>Базовая стоимость (без отделки и региона):</b>\n"
        f"• Коробка дома: {format_price(house.base_house_cost)} ₽\n"
        f"• Коммуникации: {format_price(house.base_communications)} ₽\n"
        f"• Благоустройство: {format_price(house.base_landscaping)} ₽\n\n"
        f"🎨 <b>Шаг 3 из 3: Выберите тип внутренней отделки</b>"
    )
    
    builder = InlineKeyboardBuilder()
    
    # Кнопки для типов отделки
    for key, interior in INTERIOR_TYPES.items():
        emoji = "🛠️" if key == "eco" else "🏠" if key == "standard" else "✨"
        builder.button(
            text=f"{emoji} {interior.name} ({format_price(interior.cost_per_m2)} ₽/м²)",
            callback_data=f"interior_{key}"
        )
    
    builder.button(text="◀️ Назад (выбрать дом)", callback_data="start_calculation")
    builder.adjust(1)
    
    # Пробуем отправить фото дома
    try:
        photo_path = IMAGES_PATH["houses"].get(house_size)
        if photo_path:
            photo = FSInputFile(photo_path)
            await callback.message.answer_photo(
                photo=photo,
                caption=text,
                reply_markup=builder.as_markup(),
                parse_mode="HTML"
            )
            await callback.message.delete()
        else:
            await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    except Exception as e:
        logging.error(f"Ошибка при отправке фото: {e}")
        await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    
    await state.set_state(CalculationStates.choosing_interior)
    await callback.answer()

@router.callback_query(CalculationStates.choosing_interior, F.data.startswith("interior_"))
async def process_interior(callback: CallbackQuery, state: FSMContext):
    """Обработка выбора типа отделки и показ результата"""
    user_id = callback.from_user.id
    interior_key = callback.data.replace("interior_", "")
    interior = INTERIOR_TYPES[interior_key]
    
    # Получаем сохраненные данные
    region_key = user_data[user_id]["region"]
    house_size = user_data[user_id]["house_size"]
    
    # Рассчитываем полную стоимость
    calc = calculate_total(region_key, house_size, interior_key)
    
    # Формируем результат
    result_text = (
        f"✅ <b>ГОТОВО! Ваш расчет:</b>\n\n"
        f"📍 <b>Регион:</b> {calc['region_name']}\n"
        f"🏠 <b>Участок:</b> {house_size} соток\n"
        f"📐 <b>Площадь дома:</b> {calc['area']} м²\n"
        f"🛏️ <b>Спальни:</b> {calc['bedrooms']}\n"
        f"🚽 <b>Санузлы:</b> {calc['bathrooms']}\n"
        f"🎨 <b>Отделка:</b> {calc['interior_name']}\n\n"
        
        f"<b>ПОЛНАЯ СМЕТА (2026 год):</b>\n"
        f"1️⃣ Участок земли: {format_price(calc['land'])} ₽\n"
        f"2️⃣ Строительство дома (коробка): {format_price(calc['house'])} ₽\n"
        f"3️⃣ Внутренняя отделка: {format_price(calc['interior'])} ₽\n"
        f"4️⃣ Коммуникации: {format_price(calc['communications'])} ₽\n"
        f"5️⃣ Благоустройство: {format_price(calc['landscaping'])} ₽\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 <b>ИТОГО: {format_price(calc['total'])} ₽</b>\n\n"
        
        f"<b>Что входит в отделку:</b>\n"
    )
    
    # Добавляем особенности отделки
    for feature in calc['interior_features']:
        result_text += f"• {feature}\n"
    
    result_text += f"\n💡 <b>Совет:</b> Для точного расчета обратитесь к местным строительным компаниям."
    
    # Создаем клавиатуру для дальнейших действий
    builder = InlineKeyboardBuilder()
    builder.button(text="🔄 Новый расчет", callback_data="start_calculation")
    builder.button(text="📊 Скачать смету (PDF)", callback_data="download_estimate")
    builder.button(text="📞 Связаться с консультантом", callback_data="contact_consultant")
    builder.button(text="◀️ В главное меню", callback_data="back_to_start")
    builder.adjust(1)
    
    # Пробуем отправить фото интерьера
    try:
        photo_path = IMAGES_PATH["interiors"].get(interior_key)
        if photo_path:
            photo = FSInputFile(photo_path)
            await callback.message.answer_photo(
                photo=photo,
                caption=result_text,
                reply_markup=builder.as_markup(),
                parse_mode="HTML"
            )
            await callback.message.delete()
        else:
            await callback.message.edit_text(result_text, reply_markup=builder.as_markup(), parse_mode="HTML")
    except Exception as e:
        logging.error(f"Ошибка при отправке фото: {e}")
        await callback.message.edit_text(result_text, reply_markup=builder.as_markup(), parse_mode="HTML")
    
    # Очищаем состояние
    await state.clear()
    await callback.answer()

@router.callback_query(F.data == "download_estimate")
async def download_estimate(callback: CallbackQuery):
    """Заглушка для скачивания сметы"""
    await callback.answer("Функция в разработке. Скоро вы сможете скачать смету в PDF формате!", show_alert=True)

@router.callback_query(F.data == "contact_consultant")
async def contact_consultant(callback: CallbackQuery):
    """Заглушка для связи с консультантом"""
    text = (
        "📞 <b>Связь с консультантом</b>\n\n"
        "Для получения профессиональной консультации обратитесь к нашим партнерам:\n\n"
        "🏢 <b>СтройКонсалт</b>\n"
        "📱 +7 (999) 123-45-67\n"
        "🌐 www.stroyconsult.ru\n\n"
        "🏢 <b>ДомСтройПроект</b>\n"
        "📱 +7 (999) 765-43-21\n"
        "🌐 www.domstroy.ru\n\n"
        "Или напишите нам на почту: info@building2026.ru"
    )
    
    builder = InlineKeyboardBuilder()
    builder.button(text="◀️ Назад", callback_data="back_to_start")
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()

@router.message()
async def handle_unknown(message: Message):
    """Обработка неизвестных команд"""
    text = (
        "Я не понимаю эту команду.\n"
        "Пожалуйста, используйте меню бота.\n"
        "Нажмите /start для начала работы."
    )
    await message.answer(text)