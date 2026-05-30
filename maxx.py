import asyncio
import logging
from aiogram import Bot, Dispatcher, html
from aiogram.filters import CommandStart
from aiogram.types import Message
from bs4 import BeautifulSoup
import aiohttp

TOKEN = "8627065119:AAGrye69v_ReItcCTrAfSh_ByvjbDVmM5EI"

KEYWORDS = [
    "автоматические ворота", "противопожарные ворота", "ворота", "секционные ворота", 
    "промышленные ворота", "откатные ворота", "обслуживание подъемно-секционных ворот", 
    "автоматика для ворот", "монтаж ворот", "комплектующие для ворот", 
    "все виды жалюзи и рулонных штор", "жалюзи", "жалюзи для контрактов", "ламели", 
    "пульт ду", "пульты управления", "роллеты", "шлагбаумы поставка и монтаж под ключ", 
    "рольставни", "шлагбаум"
]

REGIONS = [
    "иркутская область", "республика бурятия", "забайкальский край", "красноярский край"
]

bot = Bot(token=TOKEN)
dp = Dispatcher()

async def fetch_real_tenders():
    url = "https://zakupki.gov.ru"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    params = {
        "morphology": "on",
        "pageNumber": "1",
        "sortDirection": "false",
        "recordsPerPage": "_50",
        "showDeliveryPlaceInfo": "on",
        "fz44": "on",
        "fz223": "on",
        "orderStages": "AF"
    }
    found_list = []
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params, headers=headers, timeout=15) as response:
                if response.status != 200:
                    return found_list
                
                html_text = await response.text()
                soup = BeautifulSoup(html_text, 'html.parser')
                cards = soup.find_all('div', class_='search-registry-entry-block')
                
                for card in cards:
                    text_block = card.find('div', class_='registry-entry__body-value')
                    title = text_block.text.strip().lower() if text_block else ""
                    
                    region_block = card.find('div', class_='registry-entry__body-block')
                    region_text = region_block.text.strip().lower() if region_block else ""
                    
                    link_block = card.find('div', class_='registry-entry__header-start__number')
                    if link_block and link_block.find('a'):
                        link = "https://zakupki.gov.ru" + link_block.find('a')['href']
                    else:
                        link = ""
                    
                    match_keyword = any(word in title for word in KEYWORDS)
                    match_region = any(reg in region_text for reg in REGIONS)
                    
                    if match_keyword and match_region and link:
                        found_list.append({"link": link})
                        
    except Exception:
        pass
        
    return found_list

@dp.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    found_tenders = await fetch_real_tenders()
    
    if found_tenders:
        for tender in found_tenders:
            await message.answer(f"я нашел закупку, вот ссылка: {tender['link']}")
    else:
        await message.answer("к сожалению, я не нашел подходящую закупку")

async def main() -> None:
    logging.basicConfig(level=logging.ERROR)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
