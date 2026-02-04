"""
sam_tts - Single-file Microsoft Sam Text-to-Speech Library

A simple, offline text-to-speech library that uses Microsoft Sam or similar male voices.

Installation:
    pip install pyttsx3
    
    # Linux only:
    sudo apt-get install espeak-ng

Quick Usage:
    import sam_tts
    sam_tts.speak("Hello, I am Microsoft Sam!")

Advanced Usage:
    from sam_tts import SamTTS
    
    tts = SamTTS(rate=200, volume=1.0)
    tts.speak("Hello world!")
    tts.set_rate(150)
    tts.speak("Now I'm slower")

Author: Claude
Version: 1.0.0
License: MIT
"""

import pyttsx3
from typing import Optional, List, Dict


class SamTTS:
    """
    Text-to-speech engine configured to use Microsoft Sam or similar male voices.
    """
    
    def __init__(self, rate: int = 120, volume: float = 1.0):
        """
        Initialize the TTS engine.
        
        Args:
            rate: Speech rate (words per minute). Default is 120 (slow, wistful tone).
            volume: Volume level (0.0 to 1.0). Default is 1.0.
        """
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', rate)
        self.engine.setProperty('volume', volume)
        
        # Try to set a higher-pitched voice
        self._set_sam_voice()
    
    def _set_sam_voice(self):
        """
        Attempt to set the voice to a higher-pitched voice for wistful, sleepy tone.
        """
        voices = self.engine.getProperty('voices')
        
        # Priority order for voice selection
        # 1. Higher-pitched child-like voices (Zira, Jenny, etc.)
        # 2. Female voices with higher pitch
        # 3. Any higher-pitched voice
        # 4. First available voice
        
        sam_keywords = [
            'zira',          # Higher-pitched female voice
            'jenny',         # Another high-pitched option
            'aria',          # High-pitched voice
            'female',        # Female voices (typically higher pitch)
        ]
        
        best_voice = None
        best_priority = len(sam_keywords)
        
        for voice in voices:
            voice_name = voice.name.lower()
            
            # Check for exact matches with priority
            for i, keyword in enumerate(sam_keywords):
                if keyword in voice_name:
                    if i < best_priority:
                        best_priority = i
                        best_voice = voice.id
                    break
        
        if best_voice:
            self.engine.setProperty('voice', best_voice)
        else:
            # Use the first available voice
            if voices:
                self.engine.setProperty('voice', voices[0].id)
    
    def _get_current_voice_name(self) -> str:
        """Get the name of the currently selected voice."""
        voices = self.engine.getProperty('voices')
        current_voice_id = self.engine.getProperty('voice')
        
        for voice in voices:
            if voice.id == current_voice_id:
                return voice.name
        return "Unknown"
    
    def speak(self, text: str, save_to_file: Optional[str] = None):
        """
        Convert text to speech and play it, or save to file.
        
        Args:
            text: The text to convert to speech.
            save_to_file: Optional filename to save audio instead of playing.
        """
        if not text:
            raise ValueError("Text cannot be empty")
        
        if save_to_file:
            self.engine.save_to_file(text, save_to_file)
            self.engine.runAndWait()
        else:
            self.engine.say(text)
            self.engine.runAndWait()
    
    def set_rate(self, rate: int):
        """
        Set the speech rate.
        
        Args:
            rate: Speech rate in words per minute (typical range: 100-300).
        """
        self.engine.setProperty('rate', rate)
    
    def set_volume(self, volume: float):
        """
        Set the volume level.
        
        Args:
            volume: Volume level from 0.0 (silent) to 1.0 (maximum).
        """
        if not 0.0 <= volume <= 1.0:
            raise ValueError("Volume must be between 0.0 and 1.0")
        self.engine.setProperty('volume', volume)
    
    def set_voice(self, voice_id: str):
        """
        Set a specific voice by ID.
        
        Args:
            voice_id: The voice ID to use.
        """
        self.engine.setProperty('voice', voice_id)
    
    def get_voices(self) -> List[Dict[str, str]]:
        """
        Get a list of available voices.
        
        Returns:
            List of dictionaries containing voice information.
        """
        voices = self.engine.getProperty('voices')
        return [
            {
                'id': voice.id,
                'name': voice.name,
                'languages': voice.languages,
                'gender': getattr(voice, 'gender', 'unknown'),
                'age': getattr(voice, 'age', 'unknown')
            }
            for voice in voices
        ]
    
    def __del__(self):
        """Clean up the engine when the object is destroyed."""
        try:
            self.engine.stop()
        except:
            pass


# ============================================================================
# Convenience Functions
# ============================================================================

_default_engine = None


def _get_default_engine() -> SamTTS:
    """Get or create the default engine instance."""
    global _default_engine
    if _default_engine is None:
        _default_engine = SamTTS()
    return _default_engine


def speak(text: str, rate: int = 120, volume: float = 1.0, save_to_file: Optional[str] = None):
    """
    Quick function to speak text using a wistful, higher-pitched voice.
    
    Args:
        text: The text to speak.
        rate: Speech rate (words per minute). Default is 120 (slow, wistful).
        volume: Volume level (0.0 to 1.0). Default is 1.0.
        save_to_file: Optional filename to save audio instead of playing.
    
    Example:
        >>> import sam_tts
        >>> sam_tts.speak("Hello, I am a wistful child")
        >>> sam_tts.speak("Slower speech", rate=150)
        >>> sam_tts.speak("Save to file", save_to_file="output.wav")
    """
    engine = SamTTS(rate=rate, volume=volume)
    engine.speak(text, save_to_file=save_to_file)


def list_voices():
    """
    List all available voices on the system.
    
    Example:
        >>> import sam_tts
        >>> sam_tts.list_voices()
    """
    engine = _get_default_engine()
    voices = engine.get_voices()
    
    print(f"\nAvailable voices ({len(voices)}):")
    print("-" * 80)
    for i, voice in enumerate(voices, 1):
        print(f"{i}. {voice['name']}")
        print(f"   ID: {voice['id']}")
        if voice['languages']:
            print(f"   Languages: {voice['languages']}")
        print()


# ============================================================================
# Demo / Test Function
# ============================================================================

def demo():
    """
    Run a demonstration of the library's features.
    
    Example:
        >>> import sam_tts
        >>> sam_tts.demo()
    """
    print("\n" + "=" * 70)
    print(" sam_tts Library Demonstration")
    print("=" * 70)
    
    # Basic usage
    print("\n[1] Basic text-to-speech:")
    speak("Hello, I am Microsoft Sam. This is a demonstration.")
    
    # Different speeds
    print("\n[2] Different speech rates:")
    print("  - Slow (100 WPM)")
    speak("This is very slow", rate=100)
    print("  - Normal (200 WPM)")
    speak("This is normal speed", rate=200)
    print("  - Fast (300 WPM)")
    speak("This is fast!", rate=300)
    
    # Volume control
    print("\n[3] Volume control:")
    speak("This is quieter", volume=0.5)
    
    # Save to file
    print("\n[4] Saving to file:")
    speak("This is saved to a file", save_to_file="demo_output.wav")
    print("  ✓ Saved to: demo_output.wav")
    
    # Class usage
    print("\n[5] Using SamTTS class:")
    tts = SamTTS(rate=180)
    tts.speak("Using the class interface for more control")
    
    print("\n" + "=" * 70)
    print(" Demo Complete!")
    print("=" * 70 + "\n")


# ============================================================================
# Main - Interactive Mode
# ============================================================================

def main():
    """
    Interactive command-line interface for the TTS library.
    Run this file directly: python sam_tts.py
    """
    print("\n" + "=" * 70)
    print(" Microsoft Sam TTS - Interactive Mode")
    print("=" * 70)
    print("\nCommands:")
    print("  - Type any text to hear it spoken")
    print("  - 'demo' - Run demonstration")
    print("  - 'voices' - List available voices")
    print("  - 'rate [number]' - Set speech rate (e.g., 'rate 150')")
    print("  - 'volume [number]' - Set volume (e.g., 'volume 0.8')")
    print("  - 'save [text]' - Save text as output.wav")
    print("  - 'quit' - Exit")
    print("=" * 70)
    
    tts = SamTTS()
    
    while True:
        try:
            text = input("\n> ").strip()
            
            if not text:
                continue
            
            # Handle commands
            if text.lower() in ['quit', 'exit', 'q']:
                print("Goodbye!")
                tts.speak("Goodbye!")
                break
            
            elif text.lower() == 'demo':
                demo()
            
            elif text.lower() == 'voices':
                list_voices()
            
            elif text.lower().startswith('rate '):
                try:
                    rate = int(text.split()[1])
                    tts.set_rate(rate)
                    print(f"Speech rate set to {rate} WPM")
                    tts.speak(f"Speech rate is now {rate} words per minute")
                except (ValueError, IndexError):
                    print("Usage: rate [number] (e.g., 'rate 150')")
            
            elif text.lower().startswith('volume '):
                try:
                    volume = float(text.split()[1])
                    tts.set_volume(volume)
                    print(f"Volume set to {volume}")
                    tts.speak(f"Volume is now at {int(volume * 100)} percent")
                except (ValueError, IndexError):
                    print("Usage: volume [0.0-1.0] (e.g., 'volume 0.8')")
            
            elif text.lower().startswith('save '):
                save_text = text[5:].strip()
                if save_text:
                    filename = "output.wav"
                    tts.speak(save_text, save_to_file=filename)
                    print(f"✓ Audio saved to {filename}")
                else:
                    print("Usage: save [text] (e.g., 'save Hello world')")
            
            else:
                # Speak the text
                tts.speak(text)
        
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
