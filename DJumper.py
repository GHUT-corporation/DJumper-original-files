from tkinter import *
import random
import webbrowser
import math
import hashlib
import os
import sys

def get_path(filename):
    """Функція для правильного пошуку файлів у зібраному .exe"""
    try:
        # PyInstaller створює тимчасову папку _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        # Якщо запускати просто як .py файл
        base_path = os.path.abspath(".")

    return os.path.join(base_path, filename)

class ParkourGame:
    
    def __init__(self, root):
        
        self.root = root
        self.root.title("Parkour Jump")
        
        self.width = 400
        self.height = 600
        self.root.resizable(False, False)
        
        self.canvas = Canvas(self.root, width=self.width, height=self.height, highlightthickness=0)
        self.canvas.pack()

        # Завантаження картинок
        self.bg_img = PhotoImage(file="background.gif").zoom(2, 2)
        self.player_right = PhotoImage(file="parkour.gif") 
        self.player_jump_right = PhotoImage(file="parkour_jump.gif")
        self.player_left = PhotoImage(file="parkour_left.gif")
        self.player_jump_left = PhotoImage(file="parkour_jump_left.gif")
        self.platform_img = PhotoImage(file="platform.gif")
        self.starter_platform_img = PhotoImage(file="starter_platform.gif")
        self.apple_img = PhotoImage(file="apple.gif")
        self.play_btn_img = PhotoImage(file="Play_button.gif") 
        self.restart_btn_img = PhotoImage(file="RESTART_BUTTON.gif")
        self.main_menu_btn_img = PhotoImage(file="MAIN_MENU_BUTTON.gif")
        self.resume_btn_img = PhotoImage(file="RESUME_BUTTON.gif")
        self.score_icon_img = PhotoImage(file="Score.gif")
        self.weburl_img = PhotoImage(file="weburl.gif")

        self.icon_frames = [PhotoImage(file=f"Game_Icon{i}.gif") for i in range(1, 7)]

        self.current_frame = 0
        self.anim_dir = 1  
        self.anim_speed_counter = 0 
        
        self.facing = "right"
        self.game_state = "MENU" 
        self.is_paused = False
        
        # БАЗОВІ ФІЗИЧНІ НАЛАШТУВАННЯ
        self.base_gravity = 0.4                  
        self.base_jump_strength = -11.5
        self.base_apple_boost_speed = -8.5
        self.base_platform_speed = 3.0 
        
        self.plat_width = 100               
        self.starter_plat_width = 200
        self.player_id = None
        self.play_btn_id = None
        self.game_icon_id = None 

        # ==========================================
        # СИСТЕМА СЕКРЕТНОГО ЧИТУ ТА ЗАСТИГАННЯ
        # ==========================================
        self.c_press_count = 0
        self.cheat_locked = False
        self.cheat_activated = False
        self.cheat_window_open = False # Флаг застигання гри

        self.root.bind("<Motion>", self.mouse_move)
        self.root.bind("<Escape>", self.toggle_pause)
        self.root.bind("<space>", self.restart_by_space)
        self.root.bind("<KeyPress>", self.on_key_press) 
        
        self.setup_game()
        self.update()

    def on_key_press(self, event):
        # Якщо гра застигла через відкриту консоль, ігноруємо інші клавіші гри
        if self.cheat_window_open and event.char not in ['\r', '\n']:
            return

        # Гаряча клавіша 'c' або 'C' (англійська)
        if event.char in ['c', 'C']:
            if not self.cheat_locked and not self.cheat_activated:
                self.c_press_count += 1
                if self.c_press_count == 3:
                    self.c_press_count = 0
                    self.open_cheat_window()
        else:
            if event.keysym not in ['Shift_L', 'Shift_R', 'Caps_Lock']:
                self.c_press_count = 0

        # Додавання +100 балів при натисканні B / b (якщо активовано)
        if event.char in ['b', 'B']:
            if self.cheat_activated and self.game_state == "PLAYING" and not self.is_paused:
                self.score += 100
                self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")

    def open_cheat_window(self):
        if hasattr(self, 'cheat_window') and self.cheat_window.winfo_exists():
            return
            
        self.cheat_window_open = True # Застигання гри активовано!
        
        self.cheat_window = Toplevel(self.root)
        self.cheat_window.title("Console")
        self.cheat_window.geometry("450x150")
        self.cheat_window.configure(bg="black")
        self.cheat_window.resizable(False, False)
        
        x = self.root.winfo_x()
        y = self.root.winfo_y()
        self.cheat_window.geometry(f"+{x-25}+{y+200}")

        self.cheat_entry = Entry(self.cheat_window, bg="black", fg="white", font=("Courier", 14), insertbackground="white", justify="center")
        self.cheat_entry.pack(pady=20, padx=20, fill="x")
        self.cheat_entry.focus()

        self.cheat_msg = Label(self.cheat_window, text="", bg="black", fg="black", font=("Courier", 10))
        self.cheat_msg.pack(pady=5)

        self.cheat_window.bind("<Return>", self.verify_cheat)
        # Якщо гравець закриє вікно хрестиком вручну, гра відновиться
        self.cheat_window.protocol("WM_DELETE_WINDOW", self.close_cheat_window)

    def verify_cheat(self, event):
        entered_text = self.cheat_entry.get().strip()
        if entered_text == "GHUT-DJumpr":
            self.cheat_activated = True
            self.cheat_msg.config(text="Cheat has been activated!\nUse B or b key to get +100 points.", fg="#00FF00")
            self.cheat_entry.config(state="disabled") 
            # Закриваємо автоматично через 3 секунди (3000 мс)
            self.root.after(3000, self.close_cheat_window)
        else:
            self.cheat_locked = True # Блокуємо назавжди для цієї сесії
            self.close_cheat_window() # Закриваємо МОМЕНТАЛЬНО

    def close_cheat_window(self):
        if hasattr(self, 'cheat_window') and self.cheat_window.winfo_exists():
            self.cheat_window.destroy()
        self.cheat_window_open = False # Знімаємо застигання гри

    def open_link(self, event):
        webbrowser.open("https://codepen.io/Chayka-Chorney/pen/PwGrEwz")

    def get_best_score(self):
        try:
            with open("scores.txt", "r", encoding="utf-8") as f:
                lines = f.readlines()
                valid_scores = []
                for line in lines:
                    if "|" in line:
                        parts = line.strip().split("|")
                        if len(parts) == 2:
                            val_str, hash_str = parts
                            expected_hash = hashlib.md5((val_str + "djumper_secret").encode()).hexdigest()
                            if hash_str == expected_hash:
                                valid_scores.append(int(val_str))
                return max(valid_scores) if valid_scores else 0
        except:
            return 0

    def save_score(self, score):
        val_str = str(score)
        hash_str = hashlib.md5((val_str + "djumper_secret").encode()).hexdigest()
        with open("scores.txt", "a", encoding="utf-8") as file:
            file.write(f"{val_str}|{hash_str}\n")

    def setup_game(self):
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.bg_img, anchor=NW)

        self.player_x = self.width // 2
        self.player_y = self.height - 100
        self.player_vy = 0
        self.platforms = []
        self.score = 0
        self.best_score = self.get_best_score()
        self.is_paused = False
        
        self.apple_boost_timer = 0
        self.platform_count = 0
        self.next_apple_at = random.randint(30, 35)
        self.moving_cycle = 0

        self.platforms.append([self.player_x - self.starter_plat_width // 2, self.height - 30, True, True, False, False, 1])
        
        y = self.height - 100
        while y > -100:
            x = random.randint(0, self.width - self.plat_width)
            
            self.platform_count += 1
            has_apple = False
            if self.platform_count == self.next_apple_at:
                has_apple = True
                self.platform_count = 0
                self.next_apple_at = random.randint(30, 35)

            self.platforms.append([x, y, False, False, has_apple, False, 1])
            y -= random.randint(70, 130)

        if self.game_state == "MENU":
            self.game_icon_id = self.canvas.create_image(self.width//2, 120, image=self.icon_frames[0], anchor=CENTER, tags="menu_ui")
            self.canvas.create_image(self.width - 10, 10, image=self.weburl_img, anchor=NE, tags=("menu_ui", "web_link"))
            self.canvas.tag_bind("web_link", "<Button-1>", self.open_link)
            self.canvas.create_image(self.width//2 - 30, 250, image=self.score_icon_img, anchor=CENTER, tags="menu_ui")
            self.canvas.create_text(self.width//2 + 60, 250, text=str(self.best_score), fill="black", font=("Arial", 24, "bold"), anchor=W, tags="menu_ui")
            self.play_btn_id = self.canvas.create_image(self.width // 2, self.height // 2 + 150, image=self.play_btn_img, anchor=CENTER, tags=("play_button", "menu_ui"))
            self.canvas.tag_bind("play_button", "<Button-1>", self.start_playing)
        else:
            self.player_id = self.canvas.create_image(self.player_x, self.player_y, image=self.player_right, anchor=CENTER, tags="player")
            self.score_text = self.canvas.create_text(self.width - 20, 20, text=f"Score: {self.score}", fill="black", font=("Arial", 16, "bold"), anchor=NE, tags="ingame_ui")
            self.best_score_text = self.canvas.create_text(self.width - 20, 45, text=f"Best Score: {self.best_score}", fill="black", font=("Arial", 12, "bold"), anchor=NE, tags="ingame_ui")

    def animate_menu(self):
        if self.game_state == "MENU" and self.game_icon_id:
            self.anim_speed_counter += 1
            if self.anim_speed_counter % 3 == 0:
                self.current_frame += self.anim_dir
                if self.current_frame >= 5 or self.current_frame <= 0:
                    self.anim_dir *= -1
                self.canvas.itemconfig(self.game_icon_id, image=self.icon_frames[self.current_frame])

    def start_playing(self, event):
        self.game_state = "PLAYING"
        self.setup_game()

    def mouse_move(self, event):
        if self.game_state == "PLAYING" and not self.is_paused and not self.cheat_window_open:
            if event.x < self.player_x: self.facing = "left"
            elif event.x > self.player_x: self.facing = "right"
            self.player_x = event.x

    def toggle_pause(self, event):
        if self.game_state == "PLAYING" and not self.cheat_window_open:
            self.is_paused = not self.is_paused
            if self.is_paused:
                self.canvas.create_rectangle(0, 0, self.width, self.height, fill="white", stipple="gray50", tags="pause_ui")
                self.canvas.create_image(self.width//2, self.height//2, image=self.resume_btn_img, tags=("pause_ui", "res_btn"))
                self.canvas.create_image(self.width//2, self.height//2 + 90, image=self.restart_btn_img, tags=("pause_ui", "res_start_btn"))
                self.canvas.create_image(self.width//2, self.height//2 + 180, image=self.main_menu_btn_img, tags=("pause_ui", "menu_btn"))
                
                self.canvas.tag_bind("res_btn", "<Button-1>", lambda e: self.toggle_pause(None))
                self.canvas.tag_bind("res_start_btn", "<Button-1>", lambda e: self.on_restart())
                self.canvas.tag_bind("menu_btn", "<Button-1>", lambda e: self.on_main_menu())
            else:
                self.canvas.delete("pause_ui")

    def on_restart(self):
        self.game_state = "PLAYING"
        self.setup_game()

    def on_main_menu(self):
        self.game_state = "MENU"
        self.setup_game()

    def restart_by_space(self, event):
        if self.game_state == "GAME_OVER": self.on_restart()

    def draw_platforms(self):
        self.canvas.delete("platform")
        self.canvas.delete("apple")
        
        for p in self.platforms:
            if p[3]:
                self.canvas.create_image(p[0], p[1], image=self.starter_platform_img, anchor=NW, tags="platform")
            else:
                self.canvas.create_image(p[0] + (self.plat_width-67)//2, p[1], image=self.platform_img, anchor=NW, tags="platform")
            
            if p[4]:
                self.canvas.create_image(p[0] + self.plat_width // 2, p[1] - 20, image=self.apple_img, anchor=CENTER, tags="apple")
        
        self.canvas.tag_raise("player")
        self.canvas.tag_raise("ingame_ui")
        self.canvas.tag_raise("menu_ui")
        self.canvas.tag_raise("pause_ui")
        self.canvas.tag_raise("game_over_ui")

    def update(self):
        # ДОДАНО Перевірку на self.cheat_window_open — якщо консоль відкрита, ігровий цикл застигає
        if not self.is_paused and self.game_state != "GAME_OVER" and not self.cheat_window_open:
            
            if self.game_state == "PLAYING":
                # РОЗРАХУНОК ШВИДКОСТІ (ПІСЛЯ 3000 СТАЄ В 1.5 РАЗИ БІЛЬШОЮ НІЖ НА 1200)
                if self.score >= 3000:
                    current_platform_speed = (self.base_platform_speed + 12 * 0.3) * 1.5 # 6.6 * 1.5 = 9.9
                else:
                    speed_level = min(self.score // 100, 12) 
                    current_platform_speed = self.base_platform_speed + (speed_level * 0.3) 
                
                for p in self.platforms:
                    if p[5]: 
                        p[0] += p[6] * current_platform_speed
                        if p[0] <= 0:
                            p[0] = 0
                            p[6] = 1
                        elif p[0] >= self.width - self.plat_width:
                            p[0] = self.width - self.plat_width
                            p[6] = -1

            if self.game_state == "MENU":
                self.animate_menu()
                for p in self.platforms:
                    p[1] += 2
                    if p[1] > self.height:
                        p[1] = -20
                        p[0] = random.randint(0, self.width - self.plat_width)
            
            elif self.game_state == "PLAYING":
                if self.player_x > self.width:
                    self.player_x = 0
                elif self.player_x < 0:
                    self.player_x = self.width

                prev_bottom = self.player_y + 25
                
                speed_level = min(self.score // 100, 12)
                current_gravity = self.base_gravity + (speed_level * 0.04)
                current_jump_strength = self.base_jump_strength - (speed_level * 0.4)
                current_apple_speed = self.base_apple_boost_speed - (speed_level * 0.4)
                
                if self.apple_boost_timer > 0:
                    self.apple_boost_timer -= 1
                    self.player_vy = current_apple_speed
                else:
                    self.player_vy += current_gravity
                
                self.player_y += self.player_vy
                current_bottom = self.player_y + 25

                img = self.player_jump_left if (self.player_vy < 0 and self.facing == "left") else \
                      self.player_jump_right if (self.player_vy < 0) else \
                      self.player_left if self.facing == "left" else self.player_right
                self.canvas.itemconfig(self.player_id, image=img)

                for p in self.platforms:
                    if p[4]:
                        apple_x = p[0] + self.plat_width // 2
                        apple_y = p[1] - 20
                        if abs(self.player_x - apple_x) < 25 and abs(self.player_y - apple_y) < 30:
                            p[4] = False
                            self.score += 50
                            self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")
                            self.apple_boost_timer = 100

                if self.player_vy > 0: 
                    for p in self.platforms:
                        if prev_bottom <= p[1] + 10 and current_bottom >= p[1]:
                            current_width = self.starter_plat_width if p[3] else self.plat_width
                            if self.player_x + 15 > p[0] + 15 and self.player_x - 15 < p[0] + current_width - 15:
                                self.player_vy = current_jump_strength
                                if not p[2]:
                                    self.score += 10
                                    self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")
                                    p[2] = True
                                break

                if self.player_y < self.height / 2:
                    diff = (self.height / 2) - self.player_y
                    self.player_y = self.height / 2
                    for p in self.platforms:
                        p[1] += diff
                    self.platforms = [p for p in self.platforms if p[1] < self.height + 50]
                    
                    while len(self.platforms) < 10:
                        hy = min(p[1] for p in self.platforms)
                        
                        self.platform_count += 1
                        has_apple = False
                        if self.platform_count == self.next_apple_at:
                            has_apple = True
                            self.platform_count = 0
                            self.next_apple_at = random.randint(30, 35)

                        # СПАВН ПЛАТФОРМ ТА АКТИВАЦІЯ РУХОМИХ ПІСЛЯ 3000
                        is_moving = False
                        if self.score >= 3000:
                            is_moving = True # ВСІ ПЛАТФОРМИ РУХОМІ!
                        elif self.score >= 1600:
                            self.moving_cycle = (self.moving_cycle + 1) % 8
                            is_moving = self.moving_cycle < 4 
                        elif self.score >= 600:
                            self.moving_cycle = (self.moving_cycle + 1) % 15
                            is_moving = self.moving_cycle < 5 
                        elif self.score >= 200:
                            self.moving_cycle = (self.moving_cycle + 1) % 10
                            is_moving = self.moving_cycle < 2 
                        else:
                            self.moving_cycle = 0

                        direction = random.choice([-1, 1])
                        self.platforms.append([random.randint(0, self.width-self.plat_width), hy - random.randint(80, 120), False, False, has_apple, is_moving, direction])

                self.canvas.coords(self.player_id, self.player_x, self.player_y)

                if self.player_y > self.height + 50:
                    self.game_state = "GAME_OVER"
                    self.save_score(self.score)
                    self.canvas.create_image(self.width//2, self.height//2 + 50, image=self.restart_btn_img, tags=("game_over_ui", "go_restart"))
                    self.canvas.tag_bind("go_restart", "<Button-1>", lambda e: self.on_restart())

            self.draw_platforms()

        self.root.after(20, self.update)

if __name__ == "__main__":
    root = Tk()
    game = ParkourGame(root)
    root.mainloop()
