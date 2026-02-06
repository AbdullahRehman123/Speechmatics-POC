import asyncio
import os
import sounddevice as sd
from speechmatics.rt import AsyncClient, AudioFormat, TranscriptionConfig

from functions import (
    case_1_delivery_type,
    case_2_order_item,
    case_3_quantity,
    case_4_extra
)

# ======================
# CONFIG
# ======================
API_KEY = "TJkxH4thR8669tXEnpv3ruPmoOOy46wl"
SAMPLE_RATE = 16000

# ======================
# STATE
# ======================
current_case = 1
context = {}
test = ""

CASE_FUNCTIONS = {
    1: case_1_delivery_type,
    2: case_2_order_item,
    3: case_3_quantity,
    4: case_4_extra
}

# ======================
# MAIN
# ======================
async def main():
    global current_case

    client = AsyncClient(api_key=API_KEY)

    global test

    def on_transcript(msg):
        global current_case

        global test
        
        # Check if this is a final transcript (has is_eos in any result)
        results = msg.get("results", [])
        is_final = any(result.get("is_eos", False) for result in results)
        
        # Build the full transcript from all results with type 'word'
        full_transcript = ""
        for result in results:
            if result.get("type") == "word":
                alternatives = result.get("alternatives", [])
                if alternatives:
                    full_transcript += alternatives[0].get("content", "") + " "
        
        full_transcript = full_transcript.strip()
        
        if not is_final:
            if full_transcript:
                transcript_display = full_transcript[::-1]
                test = transcript_display + " " + test
                print(f"⏳ Partial: {transcript_display}")
            return
        
        if not full_transcript:
            return
        
        transcript_display = full_transcript[::-1]
        test = transcript_display + " " + test
        print(f"\n📜 User said: {transcript_display}")

        handler = CASE_FUNCTIONS.get(current_case)

        if handler is None:
            asyncio.create_task(client.stop_session())
            return

        #next_case = handler(full_transcript, context)
        next_case = handler(test, context)

        test = ""
        current_case = next_case

        if current_case is None:
            asyncio.create_task(client.stop_session())
            return

    # Register the event handler
    client.on("AddTranscript", on_transcript)

    # After client.on() registrations, add:
    client.on("RecognitionStarted", lambda msg: print("✅ Recognition started!"))
    client.on("Error", lambda msg: print(f"❌ Error: {msg}"))
    client.on("Warning", lambda msg: print(f"⚠️ Warning: {msg}"))

    # Replace the start_session line with:
    print("🔄 Starting session...")
    await client.start_session(
        transcription_config = TranscriptionConfig(
            language="ur",
            operating_point="enhanced",
            enable_partials=True
        ),
        audio_format = AudioFormat(
            encoding="pcm_s16le",
            sample_rate=SAMPLE_RATE
        )
    )
    print("✅ Session started")

    # First question
    print("🤖 Assalamualaikum! Kya aap delivery order karna chahte hain?")

    # Get the event loop before starting the stream
    loop = asyncio.get_event_loop()

    def audio_callback(indata, frames, time, status):
        asyncio.run_coroutine_threadsafe(client.send_audio(indata.tobytes()), loop)

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        callback=audio_callback
    ):
        while True:
            await asyncio.sleep(0.1)

if __name__ == "__main__":
    asyncio.run(main())