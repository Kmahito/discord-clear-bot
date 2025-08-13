import discord
import asyncio
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os

load_dotenv()

TOKEN = os.getenv("TOKEN")
CHANNEL_IDS = [int(cid) for cid in os.getenv("CHANNEL_IDS").split(",")]

intents = discord.Intents.default()
intents.messages = True
intents.guilds = True
intents.message_content = True

client = discord.Client(intents=intents)

async def delete_all_messages(channel: discord.TextChannel):
    """チャンネル内の全メッセージを削除"""
    print(f"削除開始: {channel.name}")
    deleted_count = 0
    while True:
        messages = []
        async for msg in channel.history(limit=100):
            messages.append(msg)

        if not messages:
            break

        for msg in messages:
            try:
                await msg.delete()
                deleted_count += 1
            except discord.errors.Forbidden:
                print(f"権限不足で削除できません: {channel.name}")
                return deleted_count
            except discord.errors.NotFound:
                pass

        await asyncio.sleep(1)  # API制限回避

    print(f"削除完了: {channel.name}")
    return deleted_count

async def schedule_clear():
    await client.wait_until_ready()
    while not client.is_closed():
        now = datetime.now()
        next_midnight = datetime.combine(now.date() + timedelta(days=1), datetime.min.time())
        wait_seconds = (next_midnight - now).total_seconds()

        print(f"次の削除予定時刻: {next_midnight}")
        await asyncio.sleep(wait_seconds)

        for channel_id in CHANNEL_IDS:
            channel = client.get_channel(channel_id)
            if isinstance(channel, discord.TextChannel):
                deleted_count = await delete_all_messages(channel)
                try:
                    await channel.send(f"✅ 本日の履歴を削除しました（削除数: {deleted_count}件）")
                except discord.errors.Forbidden:
                    print(f"通知権限がありません: {channel.name}")

@client.event
async def on_ready():
    print(f"ログイン完了: {client.user}")
    client.loop.create_task(schedule_clear())

client.run(TOKEN)
