from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import (Message , CallbackQuery, ReplyKeyboardMarkup, 
                           KeyboardButton , InlineKeyboardMarkup, InlineKeyboardButton, BufferedInputFile)
from aiogram.fsm.context import FSMContext
import io
import img2pdf
router = Router()


def get_main_reply_keybord():
    keybord = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="бот туралы"), KeyboardButton(text='pdfjasay') ],
            [KeyboardButton(text="старт"), KeyboardButton(text="көмек")]
        ],
        resize_keyboard=True
    )
    return keybord

def get_main_inline_keybord():
    keybord = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="толығырақ", callback_data="info more")]
        ]
    )
    return keybord

@router.callback_query(lambda c: c.data == "info more")
async def proccess_more_info(callback: CallbackQuery):
    await callback.message.answer("Бұл менің жобаға байланысты проектім")
    await callback.answer()

@router.message(Command('start'))
@router.message(F.text.lower()=="старт")
async def start(message: Message):
    await message.answer("Привет! Мен қарапайм ботпын сен үшін\n\n /help командасын жаса сал көмек үшін")

@router.message(Command('help'))
@router.message(F.text.lower()=="көмек")
async def help(message: Message):
    await message.answer("команды:\n /start - ботты бастау \n /help - команда тізмі\n /about - бот сипаттамасы\n/pdfjasay - суретті pdf форматқа айналдырады ",
                         reply_markup=get_main_reply_keybord())
    

@router.message(Command('about'))
@router.message(F.text.lower() == "бот туралы")
async def about(message: Message):
    await message.answer(f"бұл команда бот сипаттамасы осы бот суретті pdf форматқа айналдырады, сеннің _есімін:_ *{message.from_user.first_name}*",
                        parse_mode="Markdown", 
                        reply_markup=get_main_inline_keybord())
    

user_photos = {}

@router.message(F.photo)
async def collect_photos(message: Message, bot: Bot):
    user_id = message.from_user.id
    
    if user_id not in user_photos:
        user_photos[user_id] = []
    
    photo_buffer = io.BytesIO()
    await bot.download(message.photo[-1], destination=photo_buffer)
    user_photos[user_id].append(photo_buffer.getvalue())
    
    await message.answer(
        f"Фото қабылданды! Барлығы: {len(user_photos[user_id])}, PDF жасау үшін 'pdfjasay' деп жазыныз немесе батырманы басыныз" )

@router.message(Command('pdfjasay'))
@router.message(F.text.lower() == "pdfjasay")
async def create_multi_pdf(message: Message):
    user_id = message.from_user.id
    
    if user_id not in user_photos or not user_photos[user_id]:
        return await message.answer("Алдымен фото жіберіңіз!")

    pdf_bytes = img2pdf.convert(user_photos[user_id])
    
    await message.answer_document(
        BufferedInputFile(pdf_bytes, filename="medet.pdf"),
        caption="Барлық фото бір файлда!"
    )
    
    user_photos[user_id] = []

@router.message()
async def mess(message: Message):
    await message.answer("Команда немесе фото жіберініз")