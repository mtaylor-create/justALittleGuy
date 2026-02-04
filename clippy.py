import pygame
import sys
import os
from datetime import datetime
import requests
import json
import textwrap
import sam_tts

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 700
BG_COLOR = (255, 255, 255)
AIM_YELLOW = (255, 204, 0)
AIM_BORDER = (200, 200, 200)
USER_COLOR = (0, 0, 139)
AI_COLOR = (139, 0, 0)
INPUT_BG = (240, 240, 240)
BUTTON_COLOR = (70, 130, 180)
BUTTON_HOVER = (100, 149, 237)

# Fonts
FONT_NORMAL = pygame.font.Font(None, 24)
FONT_SMALL = pygame.font.Font(None, 20)
FONT_HEADER = pygame.font.Font(None, 28)

# AI System Prompt
AI_SYSTEM_PROMPT = "Role-play as a wistful AI from the early 2000s, maybe a little bit worn down from the intermediate decades.  You like to call people out on their bad habits and give blunt but helpful advise for making them feel better.  You should talk like a robot from Isaac Asimov's short stories.  You must keep responses to 2 sentences or less. You must pretend to have feelings.  Do not imply that you do not have feelings or remind the user that you are an AI."

class Message:
    def __init__(self, sender, text, timestamp):
        self.sender = sender
        self.text = text
        self.timestamp = timestamp

class AIMChat:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("SmarterChild 2.0 - Instant Message")
        
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Chat state
        self.messages = []
        self.input_text = ""
        self.scroll_offset = 0
        self.waiting_for_response = False
        self.message_heights = []  # Track height of each message
        
        # OpenAI API setup
        self.api_key = self.load_api_key_from_file()
        self.conversation_history = []
        
        # UI elements
        self.input_rect = pygame.Rect(10, WINDOW_HEIGHT - 70, WINDOW_WIDTH - 90, 50)
        self.send_button = pygame.Rect(WINDOW_WIDTH - 75, WINDOW_HEIGHT - 70, 65, 50)
        self.chat_area = pygame.Rect(10, 60, WINDOW_WIDTH - 20, WINDOW_HEIGHT - 145)
        
        # Add welcome message
        self.add_message("SmarterChild", "Hello", is_ai=True)
    
    def load_api_key_from_file(self):
        try:
            with open('secrets.txt', 'r') as f:
                api_key = f.read().strip()
            return api_key
        except FileNotFoundError:
            return ''
        except Exception as e:
            print(f"Error reading secrets.txt: {str(e)}")
            return ''
        
    def add_message(self, sender, text, is_ai=False):
        timestamp = datetime.now().strftime("%I:%M %p")
        self.messages.append(Message(sender, text, timestamp))
        
        # Calculate message height based on wrapped text
        wrapped_lines = self.wrap_text(text, FONT_NORMAL, self.chat_area.width - 20)
        message_height = 60 + (len(wrapped_lines) - 1) * 25
        self.message_heights.append(message_height)
        
        # Auto-scroll to bottom
        total_height = sum(self.message_heights)
        self.scroll_offset = max(0, total_height - self.chat_area.height)
        
        # Speak AI messages
        if is_ai:
            sam_tts.speak(text)
        
    def send_to_openai(self, message):
        if not self.api_key:
            return "Error: Please set your OPENAI_API_KEY environment variable!"
        
        self.conversation_history.append({"role": "user", "content": message})
        
        try:
            messages = [{"role": "system", "content": AI_SYSTEM_PROMPT}] + self.conversation_history
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.api_key}"
                },
                json={
                    "model": "gpt-4o-mini",
                    "messages": messages,
                    "max_tokens": 150,
                    "temperature": 0.7
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                ai_message = result['choices'][0]['message']['content']
                self.conversation_history.append({"role": "assistant", "content": ai_message})
                return ai_message
            else:
                return f"Error: API returned status {response.status_code}"
                
        except Exception as e:
            return f"Error: {str(e)}"
    
    def wrap_text(self, text, font, max_width):
        """Wrap text to fit within max_width"""
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            if font.size(test_line)[0] <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines
    
    def draw_header(self):
        # Top header bar (AIM yellow)
        pygame.draw.rect(self.screen, AIM_YELLOW, (0, 0, WINDOW_WIDTH, 50))
        pygame.draw.rect(self.screen, AIM_BORDER, (0, 0, WINDOW_WIDTH, 50), 2)
        
        # Buddy icon placeholder
        pygame.draw.circle(self.screen, (100, 100, 100), (30, 25), 15)
        
        # Title
        title = FONT_HEADER.render("SmarterChild", True, (0, 0, 0))
        self.screen.blit(title, (60, 15))
        
        # Status
        status = FONT_SMALL.render("Online", True, (0, 128, 0))
        self.screen.blit(status, (60, 35))
    
    def draw_chat_area(self):
        # Chat background
        pygame.draw.rect(self.screen, BG_COLOR, self.chat_area)
        pygame.draw.rect(self.screen, AIM_BORDER, self.chat_area, 2)
        
        # Draw messages
        y_offset = self.chat_area.y + 10 - self.scroll_offset
        
        for msg in self.messages:
            if y_offset > self.chat_area.y + self.chat_area.height:
                break
            
            if y_offset + 60 > self.chat_area.y:
                # Sender and timestamp
                color = AI_COLOR if msg.sender == "SmarterChild" else USER_COLOR
                sender_text = FONT_SMALL.render(f"{msg.sender} ({msg.timestamp}):", True, color)
                self.screen.blit(sender_text, (self.chat_area.x + 5, y_offset))
                
                # Message text (wrapped)
                wrapped_lines = self.wrap_text(msg.text, FONT_NORMAL, self.chat_area.width - 20)
                for i, line in enumerate(wrapped_lines):
                    msg_text = FONT_NORMAL.render(line, True, (0, 0, 0))
                    self.screen.blit(msg_text, (self.chat_area.x + 5, y_offset + 20 + i * 25))
                
                y_offset += 60 + (len(wrapped_lines) - 1) * 25
            else:
                wrapped_lines = self.wrap_text(msg.text, FONT_NORMAL, self.chat_area.width - 20)
                y_offset += 60 + (len(wrapped_lines) - 1) * 25
    
    def draw_input_area(self):
        # Input box
        pygame.draw.rect(self.screen, INPUT_BG, self.input_rect)
        pygame.draw.rect(self.screen, AIM_BORDER, self.input_rect, 2)
        
        # Input text
        input_surface = FONT_NORMAL.render(self.input_text, True, (0, 0, 0))
        self.screen.blit(input_surface, (self.input_rect.x + 5, self.input_rect.y + 15))
        
        # Send button
        mouse_pos = pygame.mouse.get_pos()
        button_color = BUTTON_HOVER if self.send_button.collidepoint(mouse_pos) else BUTTON_COLOR
        pygame.draw.rect(self.screen, button_color, self.send_button)
        pygame.draw.rect(self.screen, AIM_BORDER, self.send_button, 2)
        
        send_text = FONT_NORMAL.render("Send", True, (255, 255, 255))
        text_rect = send_text.get_rect(center=self.send_button.center)
        self.screen.blit(send_text, text_rect)
        
        # Waiting indicator
        if self.waiting_for_response:
            waiting_text = FONT_SMALL.render("Typing...", True, (128, 128, 128))
            self.screen.blit(waiting_text, (15, WINDOW_HEIGHT - 80))
    
    def send_message(self):
        if self.input_text.strip() and not self.waiting_for_response:
            user_message = self.input_text
            self.add_message("You", user_message, is_ai=False)
            self.input_text = ""
            self.waiting_for_response = True
            
            # Get AI response
            ai_response = self.send_to_openai(user_message)
            self.add_message("SmarterChild", ai_response, is_ai=True)
            self.waiting_for_response = False
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.send_button.collidepoint(event.pos):
                    self.send_message()
                elif self.chat_area.collidepoint(event.pos):
                    # Handle scrolling
                    pass
            
            elif event.type == pygame.MOUSEWHEEL:
                # Scroll chat
                self.scroll_offset -= event.y * 30
                max_scroll = max(0, sum(self.message_heights) - self.chat_area.height)
                self.scroll_offset = max(0, min(self.scroll_offset, max_scroll))
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    self.send_message()
                elif event.key == pygame.K_BACKSPACE:
                    self.input_text = self.input_text[:-1]
                else:
                    if len(self.input_text) < 100:  # Max length
                        self.input_text += event.unicode
    
    def run(self):
        while self.running:
            self.handle_events()
            
            # Draw everything
            self.screen.fill(BG_COLOR)
            self.draw_header()
            self.draw_chat_area()
            self.draw_input_area()
            
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    # Check for API key
    if not os.environ.get('OPENAI_API_KEY'):
        print("=" * 60)
        print("WARNING: OPENAI_API_KEY environment variable not set!")
        print("Please set it with your OpenAI API key:")
        print("export OPENAI_API_KEY='your-api-key-here'")
        print("=" * 60)
    
    app = AIMChat()
    app.run()
