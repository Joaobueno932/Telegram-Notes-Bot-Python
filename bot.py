import os
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv('TELEGRAM_TOKEN')
DB_URL = os.getenv('DB_URL', 'sqlite:///notes.db')

Base = declarative_base()
class Note(Base):
    __tablename__ = 'notes'
    id = Column(Integer, primary_key=True)
    user = Column(String)
    text = Column(Text)

engine = create_engine(DB_URL)
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Envie qualquer texto para salvar. Use /list para ver suas notas.')

async def add_note(update: Update, context: ContextTypes.DEFAULT_TYPE):
    s = Session()
    s.add(Note(user=str(update.message.from_user.id), text=update.message.text))
    s.commit()
    s.close()
    await update.message.reply_text('Anotado!')

async def list_notes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    s = Session()
    notes = s.query(Note).filter_by(user=str(update.message.from_user.id)).all()
    s.close()
    if not notes:
        await update.message.reply_text('Sem notas ainda.')
    else:
        txt = '\n'.join([f"#{n.id}: {n.text[:70]}" for n in notes])
        await update.message.reply_text(txt)

async def main():
    if not TOKEN:
        raise SystemExit('Defina TELEGRAM_TOKEN no ambiente.')
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('list', list_notes))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, add_note))
    await app.run_polling()

if __name__ == '__main__':
    import asyncio
    asyncio.run(main())
