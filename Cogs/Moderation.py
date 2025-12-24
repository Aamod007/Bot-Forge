import discord 
from discord.ext import commands
import os

class Moderation(commands.Cog):
    def __init__(self, bot): 
        self.bot = bot

    @commands.hybrid_group(name="moderate")
    async def moderate(self, ctx):
        """Moderation commands group."""
        pass
    
    @moderate.command(name="kick")
    async def kick(self, ctx, member: discord.Member, *, reason: str = None):
        """Kick a member from the server."""
        await member.kick(reason=reason)
        await ctx.send(f"{member.name} has been kicked from the server.") 

    @moderate.command(name="ban")
    async def ban(self, ctx, member: discord.Member, *, reason: str = None):
        """Ban a member from the server."""
        await member.ban(reason=reason)
        await ctx.send(f"{member.name} has been banned from the server.") 

    @moderate.command(name="unban")
    async def unban(self, ctx, user_id: str):
        """Unban a member from the server by user ID."""
        user = await self.bot.fetch_user(int(user_id))
        await ctx.guild.unban(user)
        await ctx.send(f"{user.name} has been unbanned from the server.")

async def setup(bot):
    await bot.add_cog(Moderation(bot))