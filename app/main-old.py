import speechmatics
from httpx import HTTPStatusError
import sounddevice as sd
import queue

class MicrophoneStream:
    """File-like object that reads audio from the microphone."""
    
    def __init__(self, sample_rate=16000, chunk_size=1024, channels=1):
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.channels = channels
        self.audio_queue = queue.Queue()
        self.stream = None
        self.stopped = False
        
    def __enter__(self):
        self.stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype='int16',
            blocksize=self.chunk_size,
            callback=self._audio_callback
        )
        self.stream.start()
        return self
        
    def __exit__(self, *args):
        self.stopped = True
        if self.stream:
            self.stream.stop()
            self.stream.close()
    
    def _audio_callback(self, indata, frames, time, status):
        """Callback function that receives audio data."""
        if status:
            print(f"Audio status: {status}")
        self.audio_queue.put(indata.copy().tobytes())
    
    def read(self, size=-1):
        """Read audio data from the queue."""
        if self.stopped:
            return b''
        try:
            # Get audio chunk from queue with timeout
            return self.audio_queue.get(timeout=1)
        except queue.Empty:
            if self.stopped:
                return b''
            return b''  # Return empty bytes if queue is empty

def main():

    API_KEY = "TJkxH4thR8669tXEnpv3ruPmoOOy46wl"
    LANGUAGE = "ur"  # Urdu language code
    CONNECTION_URL = "wss://eu.rt.speechmatics.com/v2"

    # Audio settings for microphone
    SAMPLE_RATE = 16000
    CHUNK_SIZE = 1024
    CHANNELS = 1

    # Create a transcription client
    ws = speechmatics.client.WebsocketClient(
        speechmatics.models.ConnectionSettings(
            url=CONNECTION_URL,
            auth_token=API_KEY,
        )
    )

    # Register the event handler for partial transcript
    ws.add_event_handler(
        event_name=speechmatics.models.ServerMessageType.AddPartialTranscript,
        event_handler=print_partial_transcript,
    )

    # Register the event handler for full transcript
    ws.add_event_handler(
        event_name=speechmatics.models.ServerMessageType.AddTranscript,
        event_handler=print_transcript,
    )

    # Define audio settings
    settings = speechmatics.models.AudioSettings(
        sample_rate=SAMPLE_RATE,
        encoding="pcm_s16le",
    )

    # Define transcription parameters
    conf = speechmatics.models.TranscriptionConfig(
        operating_point="enhanced",
        language=LANGUAGE,
        enable_partials=True,
        max_delay=1,
    )

    print("Microphone opened. Starting Urdu transcription (type Ctrl-C to stop):")

    try:
        with MicrophoneStream(sample_rate=SAMPLE_RATE, chunk_size=CHUNK_SIZE, channels=CHANNELS) as mic_stream:
            ws.run_synchronously(mic_stream, conf, settings)
    except KeyboardInterrupt:
        print("\nTranscription stopped.")
    except HTTPStatusError as e:
        if e.response.status_code == 401:
            print("Invalid API key - Check your API_KEY at the top of the code!")
        else:
            raise e


# Define an event handler to print the partial transcript
def print_partial_transcript(msg):
    print(f"[partial] {msg['metadata']['transcript']}")


# Define an event handler to print the full transcript
def print_transcript(msg):
    print(f"[   FULL] {msg['metadata']['transcript']}")


if __name__ == "__main__":
    main()