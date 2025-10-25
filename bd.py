import pygame
import sys
from datetime import date

pygame.init()
WIDTH, HEIGHT = 640, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Birthday Manager")
font = pygame.font.SysFont(None, 24)
big_font = pygame.font.SysFont(None, 28)
clock = pygame.time.Clock()

# Initial 5 birthdays
birthdays = [
    date(1990, 1, 15),
    date(1988, 6, 30),
    date(2000, 12, 5),
    date(1995, 8, 22),
    date(2002, 3, 10),
]

# UI state
input_text = ""            # typed characters for new date (DD-MM-YYYY)
selected_index = None      # index of clicked/selected birthday
message = ""               # one-line feedback/error
message_timer = 0          # how long to show message (frames)

# UI layout
list_area = pygame.Rect(20, 50, 400, 300)
input_rect = pygame.Rect(440, 80, 180, 36)
add_button = pygame.Rect(440, 130, 80, 36)
remove_button = pygame.Rect(540, 130, 80, 36)

def format_date(d):
    return d.strftime("%d-%m-%Y")

def parse_date(text):
    # Expect DD-MM-YYYY (dashes)
    parts = text.strip().split("-")
    if len(parts) != 3:
        raise ValueError("Format DD-MM-YYYY")
    day, month, year = parts
    return date(int(year), int(month), int(day))

def set_message(msg, seconds=2):
    global message, message_timer
    message = msg
    message_timer = int(seconds * 30)  # ~30 FPS

def draw():
    screen.fill((30, 30, 30))

    # Header
    screen.blit(big_font.render("Birthday Manager", True, (240, 240, 240)), (20, 10))
    screen.blit(font.render("Click a date to select it. Type DD-MM-YYYY to add.", True, (200,200,200)), (20, 34))

    # List box
    pygame.draw.rect(screen, (50, 50, 50), list_area)
    padding = 6
    y = list_area.top + padding
    for i, b in enumerate(birthdays):
        rect = pygame.Rect(list_area.left + padding, y, list_area.width - 2*padding, 28)
        if i == selected_index:
            pygame.draw.rect(screen, (80, 120, 200), rect)
            text_color = (255, 255, 255)
        else:
            text_color = (220, 220, 220)
        screen.blit(font.render(f"{i+1}. {format_date(b)}", True, text_color), (rect.left + 6, rect.top + 4))
        y += 34

    # Input box
    pygame.draw.rect(screen, (255,255,255), input_rect, 2)
    input_surf = font.render(input_text or "DD-MM-YYYY", True, (200,200,200) if input_text else (140,140,140))
    screen.blit(input_surf, (input_rect.left + 6, input_rect.top + 8))

    # Buttons
    pygame.draw.rect(screen, (70, 160, 70), add_button)
    screen.blit(font.render("Add", True, (0,0,0)), (add_button.centerx - 14, add_button.centery - 10))
    pygame.draw.rect(screen, (200, 70, 70), remove_button)
    screen.blit(font.render("Remove", True, (0,0,0)), (remove_button.centerx - 28, remove_button.centery - 10))

    # Selected info & instructions
    sel_text = f"Selected: {format_date(birthdays[selected_index])}" if selected_index is not None else "Selected: None"
    screen.blit(font.render(sel_text, True, (200,200,200)), (440, 40))
    screen.blit(font.render("Press Enter to Add, Delete to Remove, Esc to Quit", True, (160,160,160)), (20, HEIGHT - 28))

    # Message
    if message:
        pygame.draw.rect(screen, (40,40,40), (20, HEIGHT - 60, WIDTH - 40, 28))
        screen.blit(font.render(message, True, (255,200,80)), (26, HEIGHT - 56))

    pygame.display.flip()

def add_date_from_input():
    global input_text, selected_index
    text = input_text.strip()
    if not text:
        set_message("Input is empty")
        return
    try:
        d = parse_date(text)
    except Exception as e:
        set_message(f"Invalid date: {e}")
        return
    birthdays.append(d)
    input_text = ""
    selected_index = len(birthdays) - 1
    set_message("Date added", 1.2)

def remove_selected():
    global selected_index
    if selected_index is None or not (0 <= selected_index < len(birthdays)):
        set_message("No date selected to remove")
        return
    removed = birthdays.pop(selected_index)
    set_message(f"Removed {format_date(removed)}", 1.2)
    # adjust selection
    if selected_index >= len(birthdays):
        selected_index = len(birthdays) - 1
    if len(birthdays) == 0:
        selected_index = None

def handle_mouse(pos):
    global selected_index
    # Click in list items
    if list_area.collidepoint(pos):
        rel_y = pos[1] - (list_area.top + 6)
        idx = rel_y // 34
        if 0 <= idx < len(birthdays):
            selected_index = int(idx)
            set_message(f"Selected {format_date(birthdays[selected_index])}", 1.0)
            return
    # Buttons
    if add_button.collidepoint(pos):
        add_date_from_input()
    elif remove_button.collidepoint(pos):
        remove_selected()
    # Click input to focus (we treat always focused so clicking just places caret not implemented)
    if input_rect.collidepoint(pos):
        # nothing special, typing always goes to input_text
        pass

def main():
    global input_text, message_timer, message
    running = True
    while running:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    running = False
                elif ev.key == pygame.K_RETURN or ev.key == pygame.K_KP_ENTER:
                    add_date_from_input()
                elif ev.key == pygame.K_DELETE or ev.key == pygame.K_BACKSPACE and pygame.key.get_mods() & pygame.KMOD_CTRL:
                    # Ctrl+Backspace -> clear input (helper); Delete -> remove selected
                    remove_selected()
                elif ev.key == pygame.K_BACKSPACE:
                    # regular backspace for input
                    input_text = input_text[:-1]
                else:
                    # accept digits and '-' only
                    ch = ev.unicode
                    if ch and (ch.isdigit() or ch == '-'):
                        input_text += ch
            elif ev.type == pygame.MOUSEBUTTONDOWN:
                if ev.button == 1:  # left click
                    handle_mouse(ev.pos)

        # message timer
        if message_timer > 0:
            message_timer -= 1
            if message_timer == 0:
                message = ""

        draw()
        clock.tick(30)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
