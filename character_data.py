current_party: list = []
prompt = ""

# Define the character class and all related methods for combat, leveling, skills, stats, etc.
class Character:
    def __init__(self, c_data, rohane):
        self.name = c_data["name"]
        # Check if the character being initiated is Rohane. If so, set his level to 1.
        # If not, set the character's starting level equal to Rohane's current level.
        if not rohane:
            self.level = 1
        else:
            self.level = rohane # type: ignore
            # May need to iterate through some other stat upgrades here for new party members
        self.health = c_data["health_init"]
        self.max_health = c_data["health_init"]
        self.speed = c_data["speed_init"]
        self.damage = c_data["damage_init"]
        self.accuracy = c_data["accuracy_init"]
        self.phys_res = c_data["phys_res_init"]
        self.mag_res = c_data["mag_res_init"]
        self.exp = 0
        self.exp_max = 1000
        self.skills = []
        self.skill_points = 1
        self.status = "alive"
        self.status_effects = [("mezmerize", 6.3), ("haste", 22), ("phys_res", -5.5)] # TEMP FOR TESTING
        self.icon_name = c_data["icon_name"]
        self.combat_icon = c_data["combat_icon"]

        if len(current_party) == 4:
            pass # need to bring up a UI prompting the player to remove a character from their party
        
        # Add the new character to the party or don't, depending on the player's choice
        global prompt
        if True: # Adjust this later to be true if the player chose to eject another party member
            current_party.append(self)
            prompt = f"You have removed <REMOVED CHARACTER> from your party and added {self.name}."
        else:
            prompt = f"You have chosen not to add {self.name} to your party."


    def LevelUp(self):
        self.exp -= self.exp_max
        self.level += 1
        self.exp_max = int(self.exp_max * 1.02 + 1200)
        self.skill_points += 1
        # need to add a way to select a new skill from available skills
        # or to level up an existing skill


# Create a dictionary for each pre-defined character containing their initial stats and info

rohane = {
    "name": "Rohane",
    "icon_name": "rohane_icon",
    "combat_icon": "rohane_combat.png",
    "health_init": 25,
    "health_gain": 7,
    "speed_init": 9,
    "speed_gain": -0.05,
    "damage_init": 5,
    "damage_gain": 2,
    "accuracy_init": 70,
    "accuracy_gain": 1,
    "phys_res_init": 20,
    "phys_res_gain": 1,
    "mag_res_init": 15,
    "mag_res_gain": 1,
    "skills": {
        "Critical Attacks": [], # the mechanics of how these work will need to be figured out
        "Damage Increase": [],  # when designing how combat works
        "Combat Focus": [],
        "Stunning Strikes": [],
        "Battles Taunt": [],
        "Innate Magic Resistance": [],
        "Innate Melee Haste": []
    }
}

mipsy = {
    "name": "Mipsy",
    "icon_name": "mipsy_icon",
    "combat_icon": "mipsy_combat.png", # set this for Mipsy
    "health_init": 20,
    "health_gain": 5,
    "speed_init": 10,
    "speed_gain": -0.3,
    "damage_init": 4,
    "damage_gain": 1,
    "accuracy_init": 70,
    "accuracy_gain": 1,
    "phys_res_init": 10,
    "phys_res_gain": 1,
    "mag_res_init": 25,
    "mag_res_gain": 1,
    "skills": {
        "Direct Damage": [],
        "Group Direct Damage": [],
        "Group Haste": [],
        "Slowing": [],
        "Damage Shields": [],
        "Innate Melee Defense": [],
        "Innate Casting Haste": []
    }
}

talinia = {
    "name": "Talinia",
    "icon_name": "talinia_icon",
    "combat_icon": "talinia_combat.png", # set this for Talinia
    "health_init": 20,
    "health_gain": 6,
    "speed_init": 9,
    "speed_gain": -0.4,
    "damage_init": 7,
    "damage_gain": 2,
    "accuracy_init": 70,
    "accuracy_gain": 1,
    "phys_res_init": 15,
    "phys_res_gain": 1,
    "mag_res_init": 15,
    "mag_res_gain": 1,
    "skills": {
        "Increased Bow Damage": [],
        "Multiple Attacks": [],
        "Ranged Attacks": [],
        "Shockwave": [],
        "Slowing Strike": [],
        "Innate Magic Resistance": [],
        "Innate Melee Haste": []
    }
}

velm = {
    "name": "Velm",
    "icon_name": "velm_icon",
    "combat_icon": "velm_combat.png", # set this for Velm
    "health_init": 30,
    "health_gain": 6,
    "speed_init": 9.5,
    "speed_gain": -0.3,
    "damage_init": 8,
    "damage_gain": 1,
    "accuracy_init": 70,
    "accuracy_gain": 1,
    "phys_res_init": 15,
    "phys_res_gain": 1,
    "mag_res_init": 20,
    "mag_res_gain": 1,
    "skills": {
        "Healing": [],
        "Group Healing": [],
        "Group Shielding": [],
        "Mesmerization": [],
        "Celestial Hammer": [],
        "Innate Melee Defense": [],
        "Innate Casting Haste": []
    }
}