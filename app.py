import flask as fk
from flask import request, jsonify
from discord.ext import commands
import discord
from dotenv import load_dotenv
import os
import asyncio

load_dotenv()
TOKEN = os.getenv("TOKEN_KEY")
app = fk.Flask(__name__)
my_intents = discord.Intents.default()
my_intents.message_content = True
my_intents.members = True
my_bot = commands.Bot(
    command_prefix="?",
    intents=my_intents,
)

# Store guild_id for API operations
GUILD_ID = None

@app.route("/ban_user", methods=["GET"])
def ban_user():
    user_id = request.args.get("user_id")
    guild_id = request.args.get("guild_id") or GUILD_ID
    reason = request.args.get("reason", "Banned via API")
    
    if not user_id or not guild_id:
        return jsonify({"error": "user_id and guild_id are required"}), 400
    
    async def do_ban():
        guild = my_bot.get_guild(int(guild_id))
        if not guild:
            return {"error": "Guild not found"}
        member = guild.get_member(int(user_id))
        if member:
            await member.ban(reason=reason)
            return {"success": True, "message": f"{member.name} has been banned"}
        else:
            return {"error": "Member not found"}
    
    result = asyncio.run_coroutine_threadsafe(do_ban(), my_bot.loop).result()
    return jsonify(result)

@app.route("/unban_user", methods=["GET"])
def unban_user():
    user_id = request.args.get("user_id")
    guild_id = request.args.get("guild_id") or GUILD_ID
    
    if not user_id or not guild_id:
        return jsonify({"error": "user_id and guild_id are required"}), 400
    
    async def do_unban():
        guild = my_bot.get_guild(int(guild_id))
        if not guild:
            return {"error": "Guild not found"}
        user = await my_bot.fetch_user(int(user_id))
        await guild.unban(user)
        return {"success": True, "message": f"{user.name} has been unbanned"}
    
    result = asyncio.run_coroutine_threadsafe(do_unban(), my_bot.loop).result()
    return jsonify(result)

@app.route("/kick_user", methods=["GET"])
def kick_user():
    user_id = request.args.get("user_id")
    guild_id = request.args.get("guild_id") or GUILD_ID
    reason = request.args.get("reason", "Kicked via API")
    
    if not user_id or not guild_id:
        return jsonify({"error": "user_id and guild_id are required"}), 400
    
    async def do_kick():
        guild = my_bot.get_guild(int(guild_id))
        if not guild:
            return {"error": "Guild not found"}
        member = guild.get_member(int(user_id))
        if member:
            await member.kick(reason=reason)
            return {"success": True, "message": f"{member.name} has been kicked"}
        else:
            return {"error": "Member not found"}
    
    result = asyncio.run_coroutine_threadsafe(do_kick(), my_bot.loop).result()
    return jsonify(result)

@my_bot.hybrid_group(name="serverinfo")
async def serverinfo_group(ctx):
    """Group command for server information commands."""
@serverinfo_group.command(name="details")
async def server_details(ctx):
    """Get detailed information about the server."""
    guild = ctx.guild
    info_message = (
        f"Server Name: {guild.name}\n"
        f"Server ID: {guild.id}\n"
        f"Member Count: {guild.member_count}\n"
        f"Owner: {guild.owner} (ID: {guild.owner_id})\n"
        f"Created At: {guild.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"Region: {guild.region}\n"
        f"Verification Level: {guild.verification_level}\n"
        f"Number of Roles: {len(guild.roles)}\n"
        f"Number of Emojis: {len(guild.emojis)}\n"
        f"Number of Stickers: {len(guild.stickers)}"
    )
    await ctx.send(info_message)
@serverinfo_group.command(name="summary")
async def server_summary(ctx):
    """Get a brief summary of the server."""
    guild = ctx.guild
    info_message = (
        f"Server '{guild.name}' (ID: {guild.id}) has {guild.member_count} members. "
        f"Owned by {guild.owner}."
    )
    await ctx.send(info_message)
@serverinfo_group.command(name="ids")   
async def server_ids(ctx):
    """Get important IDs related to the server."""
    guild = ctx.guild
    info_message = (
        f"Server ID: {guild.id}\n"
        f"Owner ID: {guild.owner_id}\n"
        f"Number of Roles: {len(guild.roles)}\n"
        f"Number of Emojis: {len(guild.emojis)}\n"
        f"Number of Stickers: {len(guild.stickers)}"
    )    
    await ctx.send(info_message)
@serverinfo_group.command(name="owner")
async def server_owner(ctx):
    """Get information about the server owner."""
    guild = ctx.guild
    info_message = (
        f"Owner: {guild.owner}\n"
        f"Owner ID: {guild.owner_id}\n"
        f"Account Created At: {guild.owner.created_at.strftime('%Y-%m-%d %H:%M:%S')}"
    )    
    await ctx.send(info_message)
@my_bot.hybrid_command(name="guildinfo")
async def guildinfo(ctx):
    guild_name = ctx.guild.name
    guild_id = ctx.guild.id
    member_count = ctx.guild.member_count
    owner_id = ctx.guild.owner_id
    try:
        owner = await ctx.guild.fetch_member(owner_id)
        owner_name = owner.name
    except:
        owner_name = "Unknown"
    info_message = (
        f"Guild Name: {guild_name}\n"
        f"Guild ID: {guild_id}\n"
        f"Member Count: {member_count}\n"
        f"Owner Name: {owner_name}\n"
        f"Owner ID: {owner_id}"
    )
    await ctx.send(info_message)

# --- Run both Flask and Discord bot ---
@my_bot.event
async def on_ready():
    global GUILD_ID
    if my_bot.guilds:
        GUILD_ID = my_bot.guilds[0].id
    await my_bot.tree.sync()
    print(f"Logged in as {my_bot.user}")
    print(f"Default Guild ID: {GUILD_ID}")

if __name__ == "__main__":
    import threading
    threading.Thread(target=app.run, kwargs={"port": 5000}).start()
    my_bot.run(TOKEN)