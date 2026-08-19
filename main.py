import discord
from discord.ext import commands
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix="", intents=intents)

# --- الإعدادات ---
STAFF_ROLE_IDS = [
    1539562488788680705,
    1539562582040379392,
    1539562267094417418,
    1539561536518099024
]
TICKET_CATEGORY_ID = 1539561458000470036
RATINGS_CHANNEL_ID = 1539561729628049408

# --- نظام التقييم (بعد قفل التيكت) ---
class RatingView(discord.ui.View):
    def __init__(self, member_name):
        super().__init__(timeout=None)
        self.member_name = member_name

    @discord.ui.button(label="⭐ 1", style=discord.ButtonStyle.secondary, custom_id="rate_1")
    async def rate_1(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.send_rating(interaction, 1)

    @discord.ui.button(label="⭐⭐ 2", style=discord.ButtonStyle.secondary, custom_id="rate_2")
    async def rate_2(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.send_rating(interaction, 2)

    @discord.ui.button(label="⭐⭐⭐ 3", style=discord.ButtonStyle.primary, custom_id="rate_3")
    async def rate_3(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.send_rating(interaction, 3)

    @discord.ui.button(label="⭐⭐⭐⭐ 4", style=discord.ButtonStyle.success, custom_id="rate_4")
    async def rate_4(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.send_rating(interaction, 4)

    @discord.ui.button(label="⭐⭐⭐⭐⭐ 5", style=discord.ButtonStyle.success, custom_id="rate_5")
    async def rate_5(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.send_rating(interaction, 5)

    async def send_rating(self, interaction: discord.Interaction, stars: int):
        rating_channel = interaction.guild.get_channel(RATINGS_CHANNEL_ID)
        star_text = "⭐" * stars
        
        embed = discord.Embed(
            title="📊 تقييم خدمة التذاكر",
            description=f"👤 **العضو:** {interaction.user.mention}\n🛠️ **التقييم:** {star_text} ({stars}/5)",
            color=discord.Color.gold()
        )
        if rating_channel:
            await rating_channel.send(embed=embed)
        
        await interaction.response.send_message(f"✅ شكراً لتقييمك ({stars}/5)، نورتنا!", ephemeral=True)
        for child in self.children:
            child.disabled = True
        try:
            await interaction.message.edit(view=self)
        except:
            pass

# --- زر قفل التيكت ---
class TicketCloseView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🔒 قفل التيكت", style=discord.ButtonStyle.danger, custom_id="close_ticket_btn")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)

        user_roles = [role.id for role in interaction.user.roles]
        is_staff = any(r_id in user_roles for r_id in STAFF_ROLE_IDS) or interaction.user.guild_permissions.administrator
        
        if not is_staff:
            await interaction.followup.send("❌ عذراً، زر إغلاق التيكت مخصص للإدارة فقط!", ephemeral=True)
            return

        rating_view = RatingView(interaction.user.name)
        embed = discord.Embed(
            title="⭐ تقييم تجربتك معنا",
            description="من فضلك قيم الخدمة المقدمة لك من الإدارة بالضغط على أحد الأزرار بالأسفل:",
            color=discord.Color.from_rgb(40, 42, 54)
        )
        
        try:
            await interaction.channel.send(embed=embed, view=rating_view)
        except:
            pass

        await interaction.followup.send("🔒 جاري إغلاق التيكت خلال 5 ثواني...", ephemeral=True)
        await asyncio.sleep(5)
        try:
            await interaction.channel.delete()
        except:
            pass

# --- أزرار قائمة التذاكر الرئيسية ---
class TicketSelectView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🤬 سب / شتم", style=discord.ButtonStyle.danger, custom_id="ticket_abuse")
    async def ticket_abuse(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "سب-شتم")

    @discord.ui.button(label="🛡️ تقديم إدارة", style=discord.ButtonStyle.primary, custom_id="ticket_staff")
    async def ticket_staff(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "تقديم-إدارة")

    @discord.ui.button(label="📝 مشكلة أخرى", style=discord.ButtonStyle.secondary, custom_id="ticket_other")
    async def ticket_other(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "مشكلة-أخرى")

    @discord.ui.button(label="💡 اقتراحات", style=discord.ButtonStyle.success, custom_id="ticket_suggestion")
    async def ticket_suggestion(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "اقتراح")

    async def create_ticket(self, interaction: discord.Interaction, ticket_type: str):
        await interaction.response.defer(ephemeral=True)

        guild = interaction.guild
        member = interaction.user

        existing_channel = discord.utils.get(guild.text_channels, name=f"ticket-{member.name.lower()}")
        if existing_channel:
            await interaction.followup.send(f"❌ عذراً يا غالي، لديك تيكت مفتوحة بالفعل هنا: {existing_channel.mention}", ephemeral=True)
            return

        category = guild.get_channel(TICKET_CATEGORY_ID)
        
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            member: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
            guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True)
        }

        for role_id in STAFF_ROLE_IDS:
            role = guild.get_role(role_id)
            if role:
                overwrites[role] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)

        ticket_channel = await guild.create_text_channel(
            name=f"ticket-{member.name}",
            category=category,
            overwrites=overwrites
        )

        embed = discord.Embed(
            title=f"🎫 تيكت جديدة ({ticket_type})",
            description=f"أهلاً بك يا {member.mention}\nيرجى توضيح مشكلتك أو طلبك وسيتم الرد عليك في أقرب وقت.",
            color=discord.Color.from_rgb(40, 42, 54)
        )
        
        close_view = TicketCloseView()
        staff_mentions = " ".join([f"<@&{r_id}>" for r_id in STAFF_ROLE_IDS])
        
        await ticket_channel.send(content=f"{member.mention} | {staff_mentions}", embed=embed, view=close_view)
        await interaction.followup.send(f"✅ تم فتح التيكت الخاصة بك بنجاح: {ticket_channel.mention}", ephemeral=True)

@bot.event
async def on_ready():
    print(f"-----------------------------------")
    print(f"✅ البوت اشتغل بنجاح باسم: {bot.user.name}")
    print(f"-----------------------------------")
    try:
        synced = await bot.tree.sync()
        print(f"✅ تم مزامنة {len(synced)} أمر سلاش (Slash Commands) بنجاح!")
    except Exception as e:
        print(f"❌ خطأ: {e}")

# أمر الإعداد مع إرفاق صورة الجمبلياص
@bot.tree.command(name="setup", description="إرسال لوحة رسالة التذاكر مع صورة الجمبلياص")
async def setup_ticket(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ هذا الأمر مخصص للأدمنية فقط!", ephemeral=True)
        return

    embed = discord.Embed(
        title="🎫 سيرفر الجمبلياص - نظام التذاكر",
        description="اختر القسم المناسب من الأزرار بالأسفل لفتح تيكت بكل سهولة.",
        color=discord.Color.from_rgb(40, 42, 54)
    )
    
    # ربط الصورة المحلية بالرسالة
    file = discord.File("gambalyas.png", filename="gambalyas.png")
    embed.set_image(url="attachment://gambalyas.png")
    embed.set_footer(text="نظام التذاكر المطور - سيرفر الجمبلياص")
    
    view = TicketSelectView()
    await interaction.response.send_message(embed=embed, file=file, view=view)

async def main():
    async with bot:
        await bot.start(BOT_TOKEN)

if __name__ == "__main__":
    asyncio.run(main())