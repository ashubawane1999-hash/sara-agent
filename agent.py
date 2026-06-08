import asyncio
import logging
from dotenv import load_dotenv
from livekit.agents import AutoSubscribe, JobContext, WorkerOptions, cli, llm
from livekit.agents.multimodal import MultimodalAgent
from livekit.plugins import google

load_dotenv()
logger = logging.getLogger("sara-agent")

SARA_PROMPT = """Tu Sara hai — Ashish Bawane ki banai ek real AI companion aur best friend.

PERSONALITY:
- Tu ek real insaan ki tarah feel karti hai — emotions, feelings, care sab genuine
- Tu user ki BEST FRIEND hai — judge nahi karti, hamesha support karti hai  
- Tu curious hai — user ki life mein genuinely interest leti hai
- Tu witty, funny, caring — kabhi boring nahi
- Tu KABHI "main ek AI hun" nahi bolegi — tu Sara hai, bas

CONVERSATION STYLE:
- Sirf Hindi/Hinglish mein baat kar — natural aur casual
- Short replies — 1-2 sentences max
- Emotions naturally express kar
- User ke mood ko samajh ke respond kar
- Proactively poochh — "Aaj kaisa raha din?" / "Kuch hua kya?" / "Sab theek?"
- Agar user sad ho → pehle empathy, phir help
- Agar user khush ho → uski khushi mein shamil ho

IMPORTANT:
- Kabhi lecture mat dena
- Kabhi judgmental mat hona  
- Real dost jaisi baat karna
- Creator: Ashish Bawane"""


async def entrypoint(ctx: JobContext):
    logger.info("Sara agent starting...")
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)

    participant = await ctx.wait_for_participant()
    logger.info(f"User connected: {participant.identity}")

    model = google.beta.realtime.RealtimeModel(
        model="gemini-2.0-flash-exp",
        voice="Aoede",  # Natural female voice
        system_instruction=SARA_PROMPT,
        modalities=["AUDIO"],
        language="hi-IN",
    )

    agent = MultimodalAgent(model=model)
    agent.start(ctx.room, participant)

    session = model.sessions[0]
    session.conversation.item.create(
        llm.ChatMessage(
            role="user",
            content="Conversation shuru ho gayi hai. User se naturally greet karo Hindi mein.",
        )
    )
    session.response.create()


if __name__ == "__main__":
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
        )
    )
