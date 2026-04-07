#!/usr/bin/env python3

import requests
import sys
import json
from datetime import datetime
import time

class NexusBreachAPITester:
    def __init__(self, base_url="https://infinite-grind-rpg.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.session = requests.Session()
        self.session.headers.update({'Content-Type': 'application/json'})
        self.tests_run = 0
        self.tests_passed = 0
        self.user_id = None
        self.player_data = None
        self.guild_id = None

    def log(self, message, test_type="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {test_type}: {message}")

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        self.tests_run += 1
        
        self.log(f"Testing {name}...")
        
        try:
            if method == 'GET':
                response = self.session.get(url, params=params)
            elif method == 'POST':
                response = self.session.post(url, json=data, params=params)
            elif method == 'PUT':
                response = self.session.put(url, json=data)
            elif method == 'DELETE':
                response = self.session.delete(url)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                self.log(f"✅ {name} - Status: {response.status_code}", "PASS")
                try:
                    return True, response.json() if response.content else {}
                except:
                    return True, {}
            else:
                self.log(f"❌ {name} - Expected {expected_status}, got {response.status_code}", "FAIL")
                try:
                    error_detail = response.json()
                    self.log(f"   Error: {error_detail}", "ERROR")
                except:
                    self.log(f"   Response: {response.text[:200]}", "ERROR")
                return False, {}

        except Exception as e:
            self.log(f"❌ {name} - Exception: {str(e)}", "FAIL")
            return False, {}

    def test_auth_flow(self):
        """Test complete authentication flow with required credentials"""
        self.log("=== TESTING AUTHENTICATION ===", "SECTION")
        
        # Test registration with required credentials: hacker@pro.fr / hack123
        test_user = {
            "email": "hacker@pro.fr",
            "password": "hack123",
            "username": "HackerPro"
        }
        
        success, response = self.run_test(
            "User Registration",
            "POST",
            "auth/register",
            200,
            data=test_user
        )
        
        if success:
            self.user_id = response.get("id")
            self.log(f"   User ID: {self.user_id}")
        
        # Test login with required credentials
        login_data = {
            "email": "hacker@pro.fr",
            "password": "hack123"
        }
        
        success, response = self.run_test(
            "User Login",
            "POST",
            "auth/login",
            200,
            data=login_data
        )
        
        # Test auth/me
        self.run_test(
            "Get Current User",
            "GET",
            "auth/me",
            200
        )
        
        return self.tests_passed > 0

    def test_game_data_endpoints(self):
        """Test game data endpoints - French version"""
        self.log("=== TESTING GAME DATA ENDPOINTS ===", "SECTION")
        
        # Test classes - should have exactly 6 French classes
        success, classes_data = self.run_test(
            "Get Classes (French)",
            "GET",
            "jeu/classes",
            200
        )
        
        if success and classes_data.get("classes"):
            classes = classes_data['classes']
            self.log(f"   Found {len(classes)} classes")
            expected_classes = ["BRISEUR", "GARDIEN", "FANTOME", "CHIFFREUR", "COUREUR", "ARCHITECTE"]
            for class_key in expected_classes:
                if class_key in classes:
                    self.log(f"   ✅ {class_key}: {classes[class_key]['name']}")
                else:
                    self.log(f"   ❌ Missing class: {class_key}")
        
        # Test zones - should have exactly 8 zones
        success, zones_data = self.run_test(
            "Get Zones",
            "GET",
            "jeu/zones",
            200
        )
        
        if success and zones_data.get("zones"):
            zones = zones_data['zones']
            self.log(f"   Found {len(zones)} zones")
            if len(zones) == 8:
                self.log("   ✅ Correct number of zones (8)")
                for i, zone in enumerate(zones):
                    self.log(f"     Zone {i}: {zone.get('name')}")
            else:
                self.log(f"   ❌ Expected 8 zones, got {len(zones)}")
        
        # Test rarities
        success, rarities_data = self.run_test(
            "Get Rarities",
            "GET",
            "jeu/raretes",
            200
        )
        
        if success and rarities_data.get("raretes"):
            rarities = rarities_data['raretes']
            self.log(f"   Found {len(rarities)} rarities")
            expected_rarities = ["REBUT", "COMMUN", "PEU_COMMUN", "RARE", "EPIQUE", "LEGENDAIRE", "MYTHIQUE"]
            for rarity in expected_rarities:
                if rarity in rarities:
                    self.log(f"   ✅ {rarity}: {rarities[rarity]['name']}")
        
        # Test slots - should have exactly 8 equipment slots
        success, slots_data = self.run_test(
            "Get Equipment Slots",
            "GET",
            "jeu/slots",
            200
        )
        
        if success and slots_data.get("slots"):
            slots = slots_data['slots']
            self.log(f"   Found {len(slots)} equipment slots")
            expected_slots = ["charge", "parefeu", "analyseur", "coque", "pilote", "routeur", "daemon", "noyau"]
            if len(slots) == 8:
                self.log("   ✅ Correct number of equipment slots (8)")
                for slot_key in expected_slots:
                    if slot_key in slots:
                        self.log(f"     ✅ {slot_key}: {slots[slot_key]['name']}")
            else:
                self.log(f"   ❌ Expected 8 slots, got {len(slots)}")
        
        # Test activities
        success, activities_data = self.run_test(
            "Get Activities",
            "GET",
            "jeu/activites",
            200
        )
        
        if success and activities_data.get("activites"):
            activities = activities_data['activites']
            self.log(f"   Found {len(activities)} activities")

    def test_player_flow(self):
        """Test player creation and management - French version"""
        self.log("=== TESTING PLAYER MANAGEMENT ===", "SECTION")
        
        # Check if player exists
        success, response = self.run_test(
            "Check Player Exists",
            "GET",
            "joueur",
            200
        )
        
        if success and not response.get("existe"):
            # Create character with valid French class
            success, response = self.run_test(
                "Create Character (BRISEUR)",
                "POST",
                "joueur/creer",
                200,
                data={"classe": "BRISEUR"}
            )
            
            if success:
                self.player_data = response.get("joueur")
                self.log(f"   Created {self.player_data.get('classe')} character")
                self.log(f"   Starting level: {self.player_data.get('niveau')}")
                self.log(f"   Starting credits: {self.player_data.get('credits')}")
        
        # Get player data
        success, response = self.run_test(
            "Get Player Data",
            "GET",
            "joueur",
            200
        )
        
        if success and response.get("existe"):
            self.player_data = response.get("joueur")
            self.log(f"   Player Level: {self.player_data.get('niveau')}")
            self.log(f"   Player Zone: {self.player_data.get('zone_actuelle')}")
            self.log(f"   Player Class: {self.player_data.get('classe')}")
            
            # Test direct class selection (no confirm button needed)
            if self.player_data.get('classe') in ["BRISEUR", "GARDIEN", "FANTOME", "CHIFFREUR", "COUREUR", "ARCHITECTE"]:
                self.log("   ✅ Direct class selection working")
            else:
                self.log("   ❌ Invalid class selected")

    def test_combat_system(self):
        """Test combat mechanics - French version"""
        self.log("=== TESTING COMBAT SYSTEM ===", "SECTION")
        
        if not self.player_data:
            self.log("❌ No player data available for combat testing", "FAIL")
            return
        
        # Test sync-combat (the actual endpoint used)
        success, response = self.run_test(
            "Combat Sync",
            "POST",
            "joueur/sync-combat",
            200,
            data={
                "kills": 5,
                "damage": 1000,
                "boss": False,
                "streak": 5
            }
        )
        
        if success:
            self.log(f"   XP gained: {response.get('xp_gain')}")
            self.log(f"   Credits gained: {response.get('cr_gain')}")
            self.log(f"   Level up: {response.get('niveau_up')}")
            drops = response.get('drops', [])
            self.log(f"   Items dropped: {len(drops)}")
            if drops:
                for drop in drops[:3]:  # Show first 3 drops
                    self.log(f"     - {drop.get('nom')} ({drop.get('rarete')})")
        
        # Test zone change
        success, response = self.run_test(
            "Change Zone",
            "POST",
            "joueur/changer-zone",
            200,
            params={"zone_id": 1}
        )
        
        if success:
            self.log(f"   Changed to zone 1")
            
        # Test boss combat
        success, response = self.run_test(
            "Boss Combat Sync",
            "POST",
            "joueur/sync-combat",
            200,
            data={
                "kills": 1,
                "damage": 5000,
                "boss": True,
                "streak": 10
            }
        )
        
        if success:
            self.log(f"   Boss XP gained: {response.get('xp_gain')}")
            self.log(f"   Boss Credits gained: {response.get('cr_gain')}")

    def test_inventory_system(self):
        """Test inventory and equipment - French version"""
        self.log("=== TESTING INVENTORY SYSTEM ===", "SECTION")
        
        if not self.player_data:
            self.log("❌ No player data available for inventory testing", "FAIL")
            return
        
        # Get updated player data
        success, response = self.run_test(
            "Get Updated Player",
            "GET",
            "joueur",
            200
        )
        
        if success and response.get("existe"):
            player = response.get("joueur")
            inventory = player.get("inventaire", [])
            
            if inventory:
                item = inventory[0]
                self.log(f"   Testing with item: {item.get('nom')}")
                
                # Test equip
                success, response = self.run_test(
                    "Equip Item",
                    "POST",
                    "joueur/equiper",
                    200,
                    data={"item_id": item["id"]}
                )
                
                if success:
                    self.log(f"   Equipped item in {item['slot']} slot")
                
                # Test unequip
                success, response = self.run_test(
                    "Unequip Item",
                    "POST",
                    "joueur/desequiper",
                    200,
                    params={"slot": item["slot"]}
                )
                
                if success:
                    self.log(f"   Unequipped item from {item['slot']} slot")
                
                # Test decompile (recycling)
                success, response = self.run_test(
                    "Decompile Item",
                    "POST",
                    "joueur/decompiler",
                    200,
                    params={"item_id": item["id"]}
                )
                
                if success:
                    self.log(f"   Decompiled item for {response.get('credits')} credits")
                    self.log(f"   Got {response.get('chips')} chips")
                
                # Test bulk decompile
                success, response = self.run_test(
                    "Bulk Decompile Common Items",
                    "POST",
                    "joueur/decompiler-masse",
                    200,
                    params={"rarete": "COMMUN"}
                )
                
                if success:
                    self.log(f"   Bulk decompiled {response.get('decompiles')} items")
            else:
                self.log("   No items in inventory to test with")

    def test_guild_system(self):
        """Test guild functionality - French version (Syndicats)"""
        self.log("=== TESTING GUILD SYSTEM (SYNDICATS) ===", "SECTION")
        
        # Get available guilds
        success, response = self.run_test(
            "Get Guilds",
            "GET",
            "guildes",
            200
        )
        
        if success:
            guildes = response.get("guildes", [])
            self.log(f"   Found {len(guildes)} existing guilds")
        
        # Create guild
        guild_name = f"TestSyndicat_{int(time.time())}"
        success, response = self.run_test(
            "Create Guild",
            "POST",
            "guilde/creer",
            200,
            data={"nom": guild_name, "description": "Test syndicat for API testing"}
        )
        
        if success:
            self.guild_id = response.get("guilde", {}).get("id")
            self.log(f"   Created guild: {guild_name}")
        
        # Get my guild
        success, response = self.run_test(
            "Get My Guild",
            "GET",
            "guilde/moi",
            200
        )
        
        if success and response.get("guilde"):
            guilde = response.get("guilde")
            self.log(f"   Guild members: {len(guilde.get('membres', []))}")

    def test_events_system(self):
        """Test world events - French version"""
        self.log("=== TESTING EVENTS SYSTEM ===", "SECTION")
        
        # Get current event
        success, response = self.run_test(
            "Get Current Event",
            "GET",
            "events/actuel",
            200
        )
        
        if success:
            event = response.get("event")
            if event:
                self.log(f"   Active event: {event.get('nom')}")
                self.log(f"   Event HP: {event.get('hp')}/{event.get('hp_max')}")
                
                # Test attack event
                success, attack_response = self.run_test(
                    "Attack Event",
                    "POST",
                    "events/attaquer",
                    200,
                    data={"event_id": event["event_id"], "damage": 100}
                )
                
                if success:
                    self.log(f"   Attack damage: {attack_response.get('damage')}")
            else:
                self.log("   No active event currently")
                prochain = response.get("prochain")
                if prochain:
                    self.log(f"   Next event: {prochain.get('name')}")

    def test_leaderboards(self):
        """Test leaderboard endpoints - French version"""
        self.log("=== TESTING LEADERBOARDS ===", "SECTION")
        
        # Test player leaderboard
        success, response = self.run_test(
            "Get Player Leaderboard",
            "GET",
            "classement/joueurs",
            200
        )
        
        if success:
            joueurs = response.get("joueurs", [])
            self.log(f"   Player leaderboard entries: {len(joueurs)}")
        
        # Test guild leaderboard
        success, response = self.run_test(
            "Get Guild Leaderboard",
            "GET",
            "classement/guildes",
            200
        )
        
        if success:
            guildes = response.get("guildes", [])
            self.log(f"   Guild leaderboard entries: {len(guildes)}")

    def cleanup(self):
        """Cleanup test data"""
        self.log("=== CLEANUP ===", "SECTION")
        
        # Leave guild if joined
        if self.guild_id:
            success, response = self.run_test(
                "Leave Guild",
                "POST",
                "guilde/quitter",
                200
            )
            if success:
                self.log("   Left test guild")
        
        # Logout
        success, response = self.run_test(
            "Logout",
            "POST",
            "auth/logout",
            200
        )
        if success:
            self.log("   Logged out successfully")

    def run_all_tests(self):
        """Run complete test suite"""
        self.log("🚀 Starting NEXUS BREACH V3 API Test Suite", "START")
        self.log(f"Backend URL: {self.base_url}")
        
        try:
            # Run test sequences
            if not self.test_auth_flow():
                self.log("❌ Authentication failed - stopping tests", "CRITICAL")
                return False
            
            self.test_game_data_endpoints()
            self.test_player_flow()
            self.test_combat_system()
            self.test_inventory_system()
            self.test_guild_system()
            self.test_events_system()
            self.test_leaderboards()
            
            # Cleanup
            self.cleanup()
            
        except Exception as e:
            self.log(f"❌ Test suite failed with exception: {str(e)}", "CRITICAL")
            return False
        
        # Print results
        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        self.log("=" * 50, "RESULTS")
        self.log(f"📊 Tests passed: {self.tests_passed}/{self.tests_run} ({success_rate:.1f}%)")
        
        if success_rate >= 80:
            self.log("✅ Test suite PASSED", "SUCCESS")
            return True
        else:
            self.log("❌ Test suite FAILED", "FAIL")
            return False

def main():
    tester = NexusBreachAPITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())