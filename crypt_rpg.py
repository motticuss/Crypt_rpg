import pygame
import random
import sys
import pickle

# --- Setup ---
pygame.init()
TILE = 32
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 640
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Bleak Falls Crypt")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 20)

# --- Colors ---
BLACK = (20, 20, 20)
GRAY = (70, 70, 70)
WHITE = (200, 200, 200)
GREEN = (50, 200, 50)
RED = (200, 50, 50)
BLUE = (50, 100, 200)
PURPLE = (150, 50, 200)
YELLOW = (255, 255, 50)

# --- Show text ---
def show_text(lines):
    screen.fill(BLACK)
    y = 50
    for line in lines:
        screen.blit(font.render(line, True, WHITE), (50, y))
        y += 30
    pygame.display.flip()
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                waiting = False


# --- Room lore ---
room_lore = {
    "S": ["A skeleton guards this chamber.", "Bones rattle as you approach."],
    "C": ["You find a chest carved with strange runes.", "Dust covers the loot."],
    "B": ["A massive skeletal figure rises from the shadows.", "The boss's hollow eyes glow with malice."],
    "H": ["You discover a hidden chamber!", "Secrets await here."],
    "D": ["A locked door blocks your path."]
}

# --- Dungeon layout ---
floor_layer = [
    "#############################",
    "#........#........#.........#",
    "#..S..........C......S......#",
    "#........#........#.........#",
    "#####.#######################",
    "#.....#..........#........#.#",
    "#.S...H......S.......C......#",
    "#.....#..........#........#.#",
    "#####.#####################.#",
    "#.....#........#..........#.#",
    "#..C.....S........S.......#.#",
    "#.....#........#..........#K#",
    "###########D#############.###",
    "#........#..........#.......#",
    "#....B...........S..#..S....#",
    "#........#..........#.......#",
    "#############################",
]

# Pad all rows to same length
max_len = max(len(row) for row in floor_layer)
for i in range(len(floor_layer)):
    if len(floor_layer[i]) < max_len:
        floor_layer[i] += '#' * (max_len - len(floor_layer[i]))

ROWS = len(floor_layer)
COLS = len(floor_layer[0])

# --- Object layer ---
object_layer = [[None for _ in range(COLS)] for _ in range(ROWS)]
for r in range(ROWS):
    for c in range(COLS):
        tile = floor_layer[r][c]
        if tile in ["S", "C", "B", "H", "K", "D"]:
            object_layer[r][c] = tile
            floor_layer[r] = floor_layer[r][:c] + '.' + floor_layer[r][c+1:]

# --- Player class ---
class Player:
    def __init__(self, name, hp, armor, spell_slots=0):
        self.name = name
        self.max_hp = hp
        self.hp = hp
        self.armor = armor
        self.spell_slots = spell_slots
        self.max_spell_slots = spell_slots
        self.burn = 0
        self.stun = 0
        self.poison = 0
        self.level = 1
        self.xp = 0
        self.damage = 5
        self.bonus_damage = 0
        self.inventory = {
            "Gold": 0,
            "Health Potion": 1,
            "Mana Potion": 1,
            "Weapon": None,
            "Armor": None,
            "Key": 0
        }
        self.skill_points = 0  # New
        self.skill_allocation = {"Health":0, "Mana":0, "Strength":0}  # Track points spent

# Gain XP & level up
    def gain_xp(self, amount):
        self.xp += amount
        while self.xp >= self.level * 100:
            self.xp -= self.level * 100
            self.level += 1
            self.max_hp += 5
            self.hp = self.max_hp
            self.damage += 1
            show_text([f"Level Up! You are now level {self.level}!",
                    f"HP increased to {self.max_hp}, Damage increased to {self.damage}!"])
            pygame.time.wait(1000)

# --- Character screen for spending skill points ---
def open_character_screen():
    selecting = True
    options = ["Health", "Mana", "Strength", "Exit"]
    selected_index = 0

    while selecting:
        screen.fill(BLACK)
        y = 50

        screen.blit(font.render(f"Level: {player.level}", True, WHITE), (50, y)); y += 30
        screen.blit(font.render(f"HP: {player.hp}/{player.max_hp}", True, WHITE), (50, y)); y += 30
        screen.blit(font.render(f"Damage: {player.damage}", True, WHITE), (50, y)); y += 30
        screen.blit(font.render(f"Spell Slots: {player.spell_slots}/{player.max_spell_slots}", True, WHITE), (50, y)); y += 40
        screen.blit(font.render(f"Skill Points: {player.skill_points}", True, YELLOW), (50, y)); y += 40

        # Show allocation
        for skill, points in player.skill_allocation.items():
            screen.blit(font.render(f"{skill}: {points}", True, WHITE), (50, y))
            y += 30

        y += 20

        # Menu
        for i, option in enumerate(options):
            color = GREEN if i == selected_index else WHITE
            screen.blit(font.render(option, True, color), (50, y))
            y += 30

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected_index = (selected_index - 1) % len(options)

                elif event.key == pygame.K_DOWN:
                    selected_index = (selected_index + 1) % len(options)

                elif event.key == pygame.K_RETURN:
                    choice = options[selected_index]

                    if choice == "Exit":
                        selecting = False

                    elif player.skill_points > 0:
                        player.skill_points -= 1
                        player.skill_allocation[choice] += 1

                        if choice == "Health":
                            player.max_hp += 5
                            player.hp += 5

                        elif choice == "Mana":
                            # +1 spell slot every 5 points
                            if player.skill_allocation["Mana"] % 5 == 0:
                                player.max_spell_slots += 1
                                player.spell_slots += 1

                        elif choice == "Strength":
                            player.damage += 1

    # Gain XP & level up
    def gain_xp(self, amount):
        self.xp += amount
        while self.xp >= self.level * 100:
            self.xp -= self.level * 100
            self.level += 1
            self.max_hp += 5
            self.hp = self.max_hp
            self.damage += 1
            show_text([f"Level Up! You are now level {self.level}!",
                       f"HP increased to {self.max_hp}, Damage increased to {self.damage}!"])
            pygame.time.wait(1000)

    # Equip item
    def equip_item(self, type, name, bonus):
        self.inventory[type] = name
        if type == "Weapon":
            self.damage += bonus
        elif type == "Armor":
            self.armor += bonus

    # Use potion
    def use_potion(self, potion):
        if potion == "Health Potion" and self.inventory["Health Potion"] > 0:
            self.hp += 20
            if self.hp > self.max_hp: self.hp = self.max_hp
            self.inventory["Health Potion"] -= 1
            show_text([f"You used a Health Potion. HP is now {self.hp}/{self.max_hp}"])
        elif potion == "Mana Potion" and self.inventory["Mana Potion"] > 0:
            self.spell_slots += 2
            if self.spell_slots > self.max_spell_slots: self.spell_slots = self.max_spell_slots
            self.inventory["Mana Potion"] -= 1
            show_text([f"You used a Mana Potion. Spell slots now {self.spell_slots}/{self.max_spell_slots}"])
        else:
            show_text([f"You don't have any {potion}!"])
        pygame.time.wait(800)

# --- Inventory display ---
def open_inventory():
    selecting = True
    options = ["Health Potion", "Mana Potion", "Exit Inventory"]
    selected_index = 0
    while selecting:
        screen.fill(BLACK)
        y = 50
        screen.blit(font.render(f"Gold: {player.inventory['Gold']}", True, YELLOW), (50, y)); y += 30
        screen.blit(font.render(f"Keys: {player.inventory['Key']}", True, GREEN), (50, y)); y += 30
        screen.blit(font.render(f"Weapon: {player.inventory['Weapon']}", True, RED), (50, y)); y += 30
        screen.blit(font.render(f"Armor: {player.inventory['Armor']}", True, BLUE), (50, y)); y += 50
        for i, option in enumerate(options):
            color = YELLOW if i == selected_index else WHITE
            screen.blit(font.render(option + (f" ({player.inventory.get(option,0)})" if option != "Exit Inventory" else ""), True, color), (50, y))
            y += 30
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP: selected_index = (selected_index - 1) % len(options)
                elif event.key == pygame.K_DOWN: selected_index = (selected_index + 1) % len(options)
                elif event.key == pygame.K_RETURN:
                    choice = options[selected_index]
                    if choice == "Exit Inventory":
                        selecting = False
                    else:
                        player.use_potion(choice)

# --- Choose class ---
def choose_class():
    choosing = True
    selected = None
    while choosing:
        screen.fill(BLACK)
        screen.blit(font.render("Choose Your Class:", True, WHITE), (50,50))
        screen.blit(font.render("1 - Wizard (HP 20 / Armor 1 / 6 Spell Slots)", True, BLUE), (50,100))
        screen.blit(font.render("2 - Paladin (HP 60 / Armor 5 / 4 Spell Slots)", True, GREEN), (50,140))
        screen.blit(font.render("3 - Ranger (HP 40 / Armor 3 / 0 Spell Slots)", True, RED), (50,180))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1: selected = Player("Wizard", 5, 1, 6); choosing = False
                elif event.key == pygame.K_2: selected = Player("Paladin", 12, 5, 4); choosing = False
                elif event.key == pygame.K_3: selected = Player("Ranger", 9, 3, 0); choosing = False

    return selected

# --- Intro story ---
def intro_story():
    story = [
        "You wake up cold and disoriented...",
        "Your body is encased in a stone sarcophagus.",
        "Memories elude you. You don't know your name, your past, or how you got here.",
        "All around you, the crypt stretches into darkness.",
        "Somewhere ahead, a faint, ominous roar echoes through the stone halls.",
        "Perhaps if you survive, you can find the way back to the world of the living...",
        "Press any key to stand and begin your journey."
    ]
    for line in story:
        screen.fill(BLACK)
        screen.blit(font.render(line, True, WHITE), (50, SCREEN_HEIGHT//3))
        pygame.display.flip()
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT: sys.exit()
                if event.type == pygame.KEYDOWN: waiting=False

# --- Main menu ---
def main_menu():
    selecting = True
    option = 0
    options = ["New Game", "Load Game", "Quit"]
    while selecting:
        screen.fill(BLACK)
        screen.blit(font.render("BLEAK FALLS CRYPT", True, WHITE), (SCREEN_WIDTH//3, 50))
        for i, text in enumerate(options):
            color = GREEN if i == option else WHITE
            screen.blit(font.render(text, True, color), (SCREEN_WIDTH//3, 150 + i*50))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP: option = (option - 1) % len(options)
                elif event.key == pygame.K_DOWN: option = (option + 1) % len(options)
                elif event.key == pygame.K_RETURN: selecting = False
    return options[option]

# --- Save / Load ---
def save_game():
    data = {"player": player, "player_pos": player_pos}
    with open("savegame.pkl", "wb") as f: pickle.dump(data, f)
    show_text(["Game saved!"])
    pygame.time.wait(800)

def load_game():
    global player, player_pos
    try:
        with open("savegame.pkl", "rb") as f:
            data = pickle.load(f)
            player = data["player"]
            player_pos = data["player_pos"]

        # ---- SAFETY PATCH FOR NEW STATS ----
        if not hasattr(player, "skill_points"):
            player.skill_points = 0

        if not hasattr(player, "skill_allocation"):
            player.skill_allocation = {"Health":0, "Mana":0, "Strength":0}

        if not hasattr(player, "max_spell_slots"):
            player.max_spell_slots = player.spell_slots

        show_text(["Game Loaded Successfully!"])

    except:
        show_text(["No Save File Found!"])


# --- Initialize game ---
menu_choice = main_menu()
if menu_choice == "New Game":
    player = choose_class()
    intro_story()
    player_pos = [1,1]
elif menu_choice == "Load Game":
    load_game()
else:
    pygame.quit()
    sys.exit()

# --- Everything else (battle, movement, draw, tile checks) goes here ---
# I can continue with the battle system and main loop next
# --- Tile & dungeon drawing ---
def draw_dungeon():
    screen.fill(BLACK)
    for r in range(ROWS):
        for c in range(COLS):
            tile = floor_layer[r][c]
            rect = pygame.Rect(c*TILE, r*TILE, TILE, TILE)
            # Floor / Wall
            if tile == '#':
                pygame.draw.rect(screen, GRAY, rect)
            else:
                pygame.draw.rect(screen, BLACK, rect)
                pygame.draw.rect(screen, WHITE, rect, 1)
            # Objects
            obj = object_layer[r][c]
            if obj:
                color_map = {"S": RED, "C": YELLOW, "B": PURPLE, "H": GRAY, "K": YELLOW, "D": GRAY}
                pygame.draw.rect(screen, color_map.get(obj, WHITE), rect)
    # Player
    px, py = player_pos
    pygame.draw.rect(screen, GREEN, (px*TILE, py*TILE, TILE, TILE))

    # HUD
    screen.blit(font.render(f"HP: {player.hp}/{player.max_hp}  Armor: {player.armor}  Level: {player.level}  XP: {player.xp}", True, WHITE), (10, SCREEN_HEIGHT - 30))
    pygame.display.flip()

# --- Simple battle system ---
def battle(enemy_name="Skeleton", enemy_hp=20, enemy_armor=1, enemy_damage=5, is_boss=False):
    if is_boss:
        enemy_name = "Boss Skeleton"
        enemy_hp = 50
        enemy_armor = 3
        enemy_damage = 10

    battle_running = True
    enemy_stun = 0
    enemy_burn = 0

    # Define loot per enemy
    enemy_loot = {
        "Skeleton": ["Gold", "Health Potion"],
        "Boss Skeleton": ["Gold", "Mana Potion", "Health Potion"]
    }

    while battle_running:
        # Apply burn damage at start of turn
        if enemy_burn > 0:
            enemy_hp -= enemy_burn
            show_text([f"{enemy_name} suffers {enemy_burn} burn damage!"])
            enemy_burn = max(0, enemy_burn - 1)
            if enemy_hp <= 0:
                enemy_hp = 0

        # Build battle options
        options = ["Attack", "Potion", "Flee"]
        if player.name == "Wizard" and player.spell_slots > 0:
            spell_options = ["Fire Blast", "Lightning Bolt", "Arcane Bolt", "Healing"]
            options = spell_options + options
        elif player.name == "Paladin" and player.spell_slots > 0:
            spell_options = ["Divine Smite", "Holy Bolt", "Healing"]
            options = spell_options + options
        elif player.name == "Ranger":
            spell_options = ["Double Shot", "Sneak Daggers", "Healing"]
            options = spell_options + options

        # Show HUD
        screen.fill(BLACK)
        screen.blit(font.render(f"Battle! {enemy_name} HP: {enemy_hp}", True, RED), (50,50))
        screen.blit(font.render(f"Your HP: {player.hp}/{player.max_hp}  Spell Slots: {player.spell_slots}/{player.max_spell_slots}", True, GREEN), (50,90))
        y = 130
        for i, opt in enumerate(options):
            screen.blit(font.render(f"{i+1} - {opt}", True, WHITE), (50, y))
            y += 30
        pygame.display.flip()

        # Get action from key press
        action = None
        while action is None:
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    key_index = event.key - pygame.K_1
                    if 0 <= key_index < len(options):
                        action = options[key_index]

        # --- Player Action ---
        if action == "Attack":
            dmg = max(player.damage + random.randint(0,3) - enemy_armor, 0)
            enemy_hp -= dmg
            show_text([f"You attack the {enemy_name} for {dmg} damage!"])

        elif action == "Potion":
            open_inventory()

        elif action == "Flee":
            show_text(["You flee from the battle!"])
            return

        # Wizard abilities
        elif player.name == "Wizard":
            if player.spell_slots <= 0:
                show_text(["Not enough spell slots!"])
            else:
                if action == "Fire Blast":
                    dmg = 10 + random.randint(0,5)
                    enemy_hp -= dmg
                    enemy_burn += 3
                    player.spell_slots -= 1
                    show_text([f"Fire Blast hits for {dmg} damage! Enemy burn applied."])
                elif action == "Lightning Bolt":
                    dmg = 8 + random.randint(0,4)
                    enemy_hp -= dmg
                    enemy_stun = 1
                    player.spell_slots -= 1
                    show_text([f"Lightning Bolt hits for {dmg} damage! Enemy stunned next turn."])
                elif action == "Arcane Bolt":
                    dmg = 6 + random.randint(0,3)
                    enemy_hp -= dmg
                    player.spell_slots -= 1
                    show_text([f"Arcane Bolt hits for {dmg} damage!"])
                elif action == "Healing":
                    heal = 15 + random.randint(0,5)
                    player.hp = min(player.max_hp, player.hp + heal)
                    player.spell_slots -= 1
                    show_text([f"You heal yourself for {heal} HP!"])

        # Paladin abilities
        elif player.name == "Paladin":
            if player.spell_slots <= 0:
                show_text(["Not enough spell slots!"])
            else:
                if action == "Divine Smite":
                    dmg = player.damage + random.randint(5,10)
                    enemy_hp -= dmg
                    player.spell_slots -= 1
                    show_text([f"Divine Smite deals {dmg} damage!"])
                elif action == "Holy Bolt":
                    dmg = player.damage + random.randint(2,6)
                    enemy_hp -= dmg
                    player.spell_slots -= 1
                    show_text([f"Holy Bolt hits for {dmg} damage!"])
                elif action == "Healing":
                    heal = 10 + random.randint(0,5)
                    player.hp = min(player.max_hp, player.hp + heal)
                    player.spell_slots -= 1
                    show_text([f"You heal yourself for {heal} HP!"])

        # Ranger abilities
        elif player.name == "Ranger":
            if action == "Double Shot":
                dmg1 = max(player.damage + random.randint(0,2) - enemy_armor, 0)
                dmg2 = max(player.damage + random.randint(0,2) - enemy_armor, 0)
                total = dmg1 + dmg2
                enemy_hp -= total
                show_text([f"Double Shot hits for {dmg1}+{dmg2}={total} damage!"])
            elif action == "Sneak Daggers":
                dmg = player.damage + random.randint(3,6)
                enemy_hp -= dmg
                show_text([f"Sneak Daggers hits for {dmg} damage!"])
            elif action == "Healing":
                heal = 10 + random.randint(0,5)
                player.hp = min(player.max_hp, player.hp + heal)
                show_text([f"You heal yourself for {heal} HP!"])

        pygame.time.wait(500)

        # --- Enemy Turn ---
        if enemy_hp > 0:
            if enemy_stun > 0:
                show_text([f"{enemy_name} is stunned and misses their turn!"])
                enemy_stun -= 1
            else:
                dmg = max(enemy_damage + random.randint(-2,2) - player.armor, 0)
                player.hp -= dmg
                show_text([f"{enemy_name} hits you for {dmg} damage!"])
                if player.hp <= 0:
                    show_text(["You have been defeated...", "Game Over!"])
                    pygame.time.wait(1000)
                    pygame.quit()
                    sys.exit()
        else:
            # Give loot
            loot_options = enemy_loot.get(enemy_name, ["Gold"])
            loot = random.choice(loot_options)
            player.inventory[loot] = player.inventory.get(loot,0) + 1
            xp_reward = 20 if not is_boss else 100
            player.gain_xp(xp_reward)
            show_text([f"You defeated {enemy_name}! Gained {xp_reward} XP and found {loot}!"])
            battle_running = False


def move_player(dx, dy):
    global prev_pos
    px, py = player_pos
    nx, ny = px+dx, py+dy
    if 0 <= nx < COLS and 0 <= ny < ROWS and floor_layer[ny][nx] != '#':
        prev_pos = [px, py]
        player_pos[0] = nx
        player_pos[1] = ny
        check_tile()
# --- Check for events on a tile ---
def check_tile():
    px, py = player_pos
    obj = object_layer[py][px]  # row = py, col = px

    # --- Show lore first ---
    if obj in room_lore:
        show_text([random.choice(room_lore[obj])])

    # --- Tile actions ---
    if obj == "S":
        battle()
        object_layer[py][px] = None

    elif obj == "B":
        battle(is_boss=True)
        object_layer[py][px] = None

    elif obj == "C":
        loot = random.choice(["Gold", "Health Potion", "Mana Potion"])
        player.inventory[loot] += 1
        show_text([f"You found a {loot}!"])
        object_layer[py][px] = None

    elif obj == "H":
        show_text(["You found a hidden room!"])
        object_layer[py][px] = None

    elif obj == "K":
        player.inventory["Key"] += 1
        show_text(["You found a key!"])
        object_layer[py][px] = None

    elif obj == "D":
        if player.inventory.get("Key",0) > 0:
            player.inventory["Key"] -= 1
            show_text(["You used a key to open the door!"])
            object_layer[py][px] = None
        else:
            show_text(["The door is locked. You need a key."])


# --- Main game loop ---
prev_pos = player_pos.copy()
running = True
while running:
    draw_dungeon()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            save_game()  # Optional: auto-save on quit
            pygame.quit()
            sys.exit()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP: move_player(0,-1)
            elif event.key == pygame.K_DOWN: move_player(0,1)
            elif event.key == pygame.K_LEFT: move_player(-1,0)
            elif event.key == pygame.K_RIGHT: move_player(1,0)
            elif event.key == pygame.K_i: open_inventory()
            elif event.key == pygame.K_F5:  # Save game
                save_game()
            elif event.key == pygame.K_F6:  # Load game
                load_game()
            elif event.key == pygame.K_c:
                open_character_screen()

