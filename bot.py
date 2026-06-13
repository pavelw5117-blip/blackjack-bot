"""
Blackjack Basic Strategy Telegram Bot
Подсказывает ход по базовой стратегии (6-8 decks, dealer stands on soft 17, DAS)

Команды:
/start — приветствие
/strategy [свои_карты] [карта_дилера] — подсказать ход
Пример: /strategy 10,6 7  или  /strategy A,7 5
"""

import logging
import os
import re

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message

logging.basicConfig(level=logging.INFO)

TOKEN = os.environ.get("BOT_TOKEN") or open("/home/hermes/blackjack_bot/token.txt").read().strip()
bot = Bot(token=TOKEN)
dp = Dispatcher()

CARD_VALUES = {
    "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7,
    "8": 8, "9": 9, "10": 10, "J": 10, "Q": 10, "K": 10, "A": 11,
}

# ----------------------------------------------------------------
# Basic Strategy charts (6-8 decks, dealer S17, DAS)
# ----------------------------------------------------------------
# Hard totals — player's hand (sum), dealer upcard -> move
# move: H=Hit, S=Stand, D=Double (if allowed, else Hit), P=Split
HARD = {
    # 5-8: always hit
    # 9 vs dealer 3-6 -> double, else hit
    9:  {2: 'H', 3: 'D', 4: 'D', 5: 'D', 6: 'D', 7: 'H', 8: 'H', 9: 'H', 10: 'H', 'A': 'H'},
    10: {2: 'D', 3: 'D', 4: 'D', 5: 'D', 6: 'D', 7: 'D', 8: 'D', 9: 'D', 10: 'H', 'A': 'H'},
    11: {2: 'D', 3: 'D', 4: 'D', 5: 'D', 6: 'D', 7: 'D', 8: 'D', 9: 'D', 10: 'D', 'A': 'D'},
    12: {2: 'H', 3: 'H', 4: 'S', 5: 'S', 6: 'S', 7: 'H', 8: 'H', 9: 'H', 10: 'H', 'A': 'H'},
    13: {2: 'S', 3: 'S', 4: 'S', 5: 'S', 6: 'S', 7: 'H', 8: 'H', 9: 'H', 10: 'H', 'A': 'H'},
    14: {2: 'S', 3: 'S', 4: 'S', 5: 'S', 6: 'S', 7: 'H', 8: 'H', 9: 'H', 10: 'H', 'A': 'H'},
    15: {2: 'S', 3: 'S', 4: 'S', 5: 'S', 6: 'S', 7: 'H', 8: 'H', 9: 'H', 10: 'H', 'A': 'H'},
    16: {2: 'S', 3: 'S', 4: 'S', 5: 'S', 6: 'S', 7: 'H', 8: 'H', 9: 'H', 10: 'H', 'A': 'H'},
    17: {2: 'S', 3: 'S', 4: 'S', 5: 'S', 6: 'S', 7: 'S', 8: 'S', 9: 'S', 10: 'S', 'A': 'S'},
}

# Soft totals (has an Ace counted as 11)
SOFT = {
    'A,2': {2: 'H', 3: 'H', 4: 'D', 5: 'D', 6: 'D', 7: 'H', 8: 'H', 9: 'H', 10: 'H', 'A': 'H'},
    'A,3': {2: 'H', 3: 'H', 4: 'D', 5: 'D', 6: 'D', 7: 'H', 8: 'H', 9: 'H', 10: 'H', 'A': 'H'},
    'A,4': {2: 'H', 3: 'H', 4: 'D', 5: 'D', 6: 'D', 7: 'H', 8: 'H', 9: 'H', 10: 'H', 'A': 'H'},
    'A,5': {2: 'H', 3: 'H', 4: 'D', 5: 'D', 6: 'D', 7: 'H', 8: 'H', 9: 'H', 10: 'H', 'A': 'H'},
    'A,6': {2: 'H', 3: 'D', 4: 'D', 5: 'D', 6: 'D', 7: 'H', 8: 'H', 9: 'H', 10: 'H', 'A': 'H'},
    'A,7': {2: 'S', 3: 'D', 4: 'D', 5: 'D', 6: 'D', 7: 'S', 8: 'S', 9: 'H', 10: 'H', 'A': 'H'},
    'A,8': {2: 'S', 3: 'S', 4: 'S', 5: 'S', 6: 'S', 7: 'S', 8: 'S', 9: 'S', 10: 'S', 'A': 'S'},
    'A,9': {2: 'S', 3: 'S', 4: 'S', 5: 'S', 6: 'S', 7: 'S', 8: 'S', 9: 'S', 10: 'S', 'A': 'S'},
}

# Pairs
PAIRS = {
    '2,2': {2: 'P', 3: 'P', 4: 'P', 5: 'P', 6: 'P', 7: 'P', 8: 'H', 9: 'H', 10: 'H', 'A': 'H'},
    '3,3': {2: 'P', 3: 'P', 4: 'P', 5: 'P', 6: 'P', 7: 'P', 8: 'H', 9: 'H', 10: 'H', 'A': 'H'},
    '4,4': {2: 'H', 3: 'H', 4: 'H', 5: 'P', 6: 'P', 7: 'H', 8: 'H', 9: 'H', 10: 'H', 'A': 'H'},
    '5,5': {2: 'D', 3: 'D', 4: 'D', 5: 'D', 6: 'D', 7: 'D', 8: 'D', 9: 'D', 10: 'H', 'A': 'H'},
    '6,6': {2: 'P', 3: 'P', 4: 'P', 5: 'P', 6: 'P', 7: 'H', 8: 'H', 9: 'H', 10: 'H', 'A': 'H'},
    '7,7': {2: 'P', 3: 'P', 4: 'P', 5: 'P', 6: 'P', 7: 'P', 8: 'H', 9: 'H', 10: 'H', 'A': 'H'},
    '8,8': {2: 'P', 3: 'P', 4: 'P', 5: 'P', 6: 'P', 7: 'P', 8: 'P', 9: 'P', 10: 'P', 'A': 'P'},
    '9,9': {2: 'P', 3: 'P', 4: 'P', 5: 'P', 6: 'P', 7: 'S', 8: 'P', 9: 'P', 10: 'S', 'A': 'S'},
    '10,10': {2: 'S', 3: 'S', 4: 'S', 5: 'S', 6: 'S', 7: 'S', 8: 'S', 9: 'S', 10: 'S', 'A': 'S'},
    'A,A': {2: 'P', 3: 'P', 4: 'P', 5: 'P', 6: 'P', 7: 'P', 8: 'P', 9: 'P', 10: 'P', 'A': 'P'},
}

MOVE_EMOJI = {
    'H': '🖐 Hit',
    'S': '✋ Stand',
    'D': '📥 Double',
    'P': '🔀 Split',
}


def parse_cards(text: str) -> list[str] | None:
    """Парсит строку вида 'A,7' или '10 6' или 'A,7 5' (две своих + карта дилера)."""
    parts = re.split(r'[\s,;]+', text.strip().upper())
    cards = []
    for p in parts:
        p = p.strip()
        if p in CARD_VALUES:
            cards.append(p)
        elif p in ('J', 'Q', 'K', 'A'):
            cards.append(p)
        elif p == '1':
            # 10 может быть написан как 1
            continue
        else:
            return None
    return cards if cards else None


def hand_type(cards: list[str]) -> tuple[str, int]:
    vals = [CARD_VALUES[c] for c in cards]
    total = sum(vals)
    has_ace = 'A' in cards

    soft = False
    if has_ace and total <= 21:
        soft = True
    elif has_ace and total > 21:
        total -= 10
        ace_count = cards.count('A')
        if ace_count >= 2:
            non_ace_sum = sum(CARD_VALUES[c] for c in cards if c != 'A')
            soft_total = non_ace_sum + 11 + (ace_count - 1) * 1
            if soft_total <= 21:
                soft = True
                total = soft_total

    return ('pair' if len(cards) == 2 and cards[0] == cards[1] else
            ('soft' if soft else 'hard'), total)


def lookup_strategy(cards: list[str], dealer_card: str) -> str | None:
    htype, total = hand_type(cards)
    dealer_raw = dealer_card.upper()
    if dealer_raw not in CARD_VALUES:
        return None

    # таблицы используют int для 2-10 и 'A' для туза
    dealer = CARD_VALUES.get(dealer_raw) if dealer_raw != 'A' else 'A'

    try:
        if htype == 'pair':
            key = f"{cards[0]},{cards[1]}"
            move = PAIRS.get(key, {}).get(dealer)
            if move is not None:
                pass  # нашли в таблице пар
            else:
                # пара не найдена (J,J / Q,Q / K,K) — считаем как хард
                htype = 'hard'

        if htype == 'hard':
            move = HARD.get(total, {}).get(dealer)
            if move is None and total <= 8:
                move = 'H'
            if move is None and total >= 17:
                move = 'S'
        elif htype == 'soft':
            non_ace = [c for c in cards if c != 'A']
            if len(non_ace) == 1:
                key = f"A,{non_ace[0]}"
                move = SOFT.get(key, {}).get(dealer)
            else:
                if total <= 17:
                    move = 'H'
                elif total == 18:
                    move = 'S' if dealer != 'A' and 2 <= dealer <= 6 else 'H'
                else:
                    move = 'S'
        # fallback для нераспознанного типа (не должно достигаться)
    except Exception:
        return None

    return move


def dealer_int(card: str) -> int:
    return CARD_VALUES.get(card.upper(), 0)


@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "🎯 *Blackjack Strategy Bot*\n\n"
        "Подсказываю ход по базовой стратегии (6-8 колод, S17, DAS).\n\n"
        "Формат:\n"
        "`/strategy твои_карты карта_дилера`\n\n"
        "Примеры:\n"
        "`/strategy A,7 5` — у тебя A и 7, у дилера 5\n"
        "`/strategy 10 6 8` — у тебя 10 и 6, у дилера 8\n"
        "`/strategy A,A 9` — пара тузов, у дилера 9\n\n"
        "Карты: 2-10, J, Q, K, A",
        parse_mode="Markdown"
    )


@dp.message(Command("strategy"))
async def cmd_strategy(message: Message):
    text = message.text[len("/strategy"):].strip()
    if not text:
        await message.answer(
            "Напиши свои карты и карту дилера.\n"
            "Пример: `/strategy A,7 5` или `/strategy 10 6 8`",
            parse_mode="Markdown"
        )
        return

    cards = parse_cards(text)
    if not cards or len(cards) < 3:
        await message.answer(
            "Неправильный формат. Нужно минимум 3 карты: твои (2+) и карта дилера.\n"
            "Пример: `/strategy A,7 5`",
            parse_mode="Markdown"
        )
        return

    player_cards = cards[:-1]
    dealer_card = cards[-1]

    if len(player_cards) < 2:
        await message.answer("Должно быть минимум 2 твоих карты.")
        return

    if dealer_card.upper() not in CARD_VALUES:
        await message.answer(f"Карта дилера '{dealer_card}' не распознана.")
        return

    move = lookup_strategy(player_cards, dealer_card)
    if move is None:
        await message.answer("Не удалось определить ход. Проверь карты.")
        return

    _, total = hand_type(player_cards)
    htype, _ = hand_type(player_cards)
    cards_str = ", ".join(player_cards)
    dealer_str = dealer_card.upper()

    response = (
        f"🃏 Твои карты: *{cards_str}* (={total})\n"
        f"🃏 Дилер: *{dealer_str}*\n\n"
        f"👉 *{MOVE_EMOJI.get(move, move)}*"
    )
    await message.answer(response, parse_mode="Markdown")


@dp.message()
async def fallback(message: Message):
    text = message.text.strip().upper()
    cards = re.split(r'[\s,;]+', text)
    if len(cards) >= 3 and all(c in CARD_VALUES for c in cards):
        player_cards = cards[:-1]
        dealer_card = cards[-1]
        move = lookup_strategy(player_cards, dealer_card)
        if move:
            _, total = hand_type(player_cards)
            cards_str = ", ".join(player_cards)
            await message.answer(
                f"🃏 *{cards_str}* (={total}) vs *{dealer_card}*  →  *{MOVE_EMOJI.get(move, move)}*",
                parse_mode="Markdown"
            )
            return

    await message.answer(
        "Используй `/start` или `/strategy A,7 5`",
        parse_mode="Markdown"
    )


if __name__ == "__main__":
    import asyncio
    asyncio.run(dp.start_polling(bot))