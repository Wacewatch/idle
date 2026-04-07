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
        """Test complete authentication flow"""
        self.log("=== TESTING AUTHENTICATION ===", "SECTION")
        
        # Test registration with required credentials
        test_user = {
            "email": "operateur@nexus.fr",
            "password": "nexus123",
            "username": "OperateurTest"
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
            "email": "operateur@nexus.fr",
            "password": "nexus123"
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
        """Test game data endpoints"""
        self.log("=== TESTING GAME DATA ENDPOINTS ===", "SECTION")
        
        # Test classes - should have exactly 6 classes
        success, classes_data = self.run_test(
            "Get Classes",
            "GET",
            "game/classes",
            200
        )
        
        if success and classes_data.get("classes"):
            classes = classes_data['classes']
            self.log(f"   Found {len(classes)} classes")
            expected_classes = ["BREACHER", "GUARDIAN", "PHANTOM", "CIPHER", "NETRUNNER", "ARCHITECT"]
            for class_key in expected_classes:
                if class_key in classes:
                    self.log(f"   ✅ {class_key}: {classes[class_key]['name']}")
                else:
                    self.log(f"   ❌ Missing class: {class_key}")
        
        # Test zones - should have exactly 8 zones
        success, zones_data = self.run_test(
            "Get Zones",
            "GET",
            "game/zones",
            200
        )
        
        if success and zones_data.get("zones"):
            zones = zones_data['zones']
            self.log(f"   Found {len(zones)} zones")
            if len(zones) == 8:
                self.log("   ✅ Correct number of zones (8)")
            else:
                self.log(f"   ❌ Expected 8 zones, got {len(zones)}")
        
        # Test rarities - should have exactly 7 rarities
        success, rarities_data = self.run_test(
            "Get Rarities",
            "GET",
            "game/rarities",
            200
        )
        
        if success and rarities_data.get("rarities"):
            rarities = rarities_data['rarities']
            self.log(f"   Found {len(rarities)} rarities")
            if len(rarities) == 7:
                self.log("   ✅ Correct number of rarities (7)")
            else:
                self.log(f"   ❌ Expected 7 rarities, got {len(rarities)}")
        
        # Test skills
        success, skills_data = self.run_test(
            "Get Skills",
            "GET",
            "game/skills",
            200
        )
        
        if success and skills_data.get("skills"):
            self.log(f"   Found {len(skills_data['skills'])} skills")

    def test_player_flow(self):
        """Test player creation and management"""
        self.log("=== TESTING PLAYER MANAGEMENT ===", "SECTION")
        
        # Check if player exists
        success, response = self.run_test(
            "Check Player Exists",
            "GET",
            "player",
            200
        )
        
        if success and not response.get("exists"):
            # Create character with valid class
            success, response = self.run_test(
                "Create Character (BREACHER)",
                "POST",
                "player/create",
                200,
                data={"player_class": "BREACHER"}
            )
            
            if success:
                self.player_data = response.get("player")
                self.log(f"   Created {self.player_data.get('class')} character")
                self.log(f"   Starting level: {self.player_data.get('level')}")
                self.log(f"   Starting credits: {self.player_data.get('credits')}")
        
        # Get player data
        success, response = self.run_test(
            "Get Player Data",
            "GET",
            "player",
            200
        )
        
        if success and response.get("exists"):
            self.player_data = response.get("player")
            self.log(f"   Player Level: {self.player_data.get('level')}")
            self.log(f"   Player Zone: {self.player_data.get('current_zone')}")
            self.log(f"   Player Class: {self.player_data.get('class')}")
            
            # Test direct class selection (no confirm button needed)
            if self.player_data.get('class') in ["BREACHER", "GUARDIAN", "PHANTOM", "CIPHER", "NETRUNNER", "ARCHITECT"]:
                self.log("   ✅ Direct class selection working")
            else:
                self.log("   ❌ Invalid class selected")

    def test_combat_system(self):
        """Test combat mechanics"""
        self.log("=== TESTING COMBAT SYSTEM ===", "SECTION")
        
        if not self.player_data:
            self.log("❌ No player data available for combat testing", "FAIL")
            return
        
        # Test combat-sync (the actual endpoint used)
        success, response = self.run_test(
            "Combat Sync",
            "POST",
            "player/combat-sync",
            200,
            data={
                "kills": 5,
                "damage": 1000,
                "is_boss": False,
                "streak": 5
            }
        )
        
        if success:
            self.log(f"   XP gained: {response.get('xp_gain')}")
            self.log(f"   Credits gained: {response.get('cr_gain')}")
            self.log(f"   Level up: {response.get('leveled')}")
            drops = response.get('drops', [])
            self.log(f"   Items dropped: {len(drops)}")
            if drops:
                for drop in drops[:3]:  # Show first 3 drops
                    self.log(f"     - {drop.get('name')} ({drop.get('rarity')})")
        
        # Test zone change
        success, response = self.run_test(
            "Change Zone",
            "POST",
            "player/change-zone",
            200,
            params={"zone_id": 1}
        )
        
        if success:
            self.log(f"   Changed to zone 1")
            
        # Test boss combat
        success, response = self.run_test(
            "Boss Combat Sync",
            "POST",
            "player/combat-sync",
            200,
            data={
                "kills": 1,
                "damage": 5000,
                "is_boss": True,
                "streak": 10
            }
        )
        
        if success:
            self.log(f"   Boss XP gained: {response.get('xp_gain')}")
            self.log(f"   Boss Credits gained: {response.get('cr_gain')}")

    def test_inventory_system(self):
        """Test inventory and equipment"""
        self.log("=== TESTING INVENTORY SYSTEM ===", "SECTION")
        
        if not self.player_data:
            self.log("❌ No player data available for inventory testing", "FAIL")
            return
        
        # Get updated player data
        success, response = self.run_test(
            "Get Updated Player",
            "GET",
            "player",
            200
        )
        
        if success and response.get("exists"):
            player = response.get("player")
            inventory = player.get("inventory", [])
            
            if inventory:
                item = inventory[0]
                self.log(f"   Testing with item: {item.get('name')}")
                
                # Test equip
                success, response = self.run_test(
                    "Equip Item",
                    "POST",
                    "player/equip",
                    200,
                    data={"item_id": item["id"]}
                )
                
                if success:
                    self.log(f"   Equipped item in {item['slot']} slot")
                
                # Test unequip
                success, response = self.run_test(
                    "Unequip Item",
                    "POST",
                    "player/unequip",
                    200,
                    params={"slot": item["slot"]}
                )
                
                if success:
                    self.log(f"   Unequipped item from {item['slot']} slot")
                
                # Test salvage (recycling)
                success, response = self.run_test(
                    "Salvage Item",
                    "POST",
                    "player/salvage",
                    200,
                    params={"item_id": item["id"]}
                )
                
                if success:
                    self.log(f"   Salvaged item for {response.get('cr_gain')} credits")
                    self.log(f"   Got {response.get('shard_gain')} data shards")
                
                # Test bulk salvage
                success, response = self.run_test(
                    "Bulk Salvage Common Items",
                    "POST",
                    "player/salvage-bulk",
                    200,
                    params={"rarity": "COMMON"}
                )
                
                if success:
                    self.log(f"   Bulk salvaged {response.get('salvaged')} items")
            else:
                self.log("   No items in inventory to test with")

    def test_guild_system(self):
        """Test guild functionality"""
        self.log("=== TESTING GUILD SYSTEM ===", "SECTION")
        
        # Get available guilds
        success, response = self.run_test(
            "Get Guilds",
            "GET",
            "guilds",
            200
        )
        
        if success:
            guilds = response.get("guilds", [])
            self.log(f"   Found {len(guilds)} existing guilds")
        
        # Create guild
        guild_name = f"TestGuild_{int(time.time())}"
        success, response = self.run_test(
            "Create Guild",
            "POST",
            "guild/create",
            200,
            data={"name": guild_name, "description": "Test guild for API testing"}
        )
        
        if success:
            self.guild_id = response.get("guild", {}).get("id")
            self.log(f"   Created guild: {guild_name}")
        
        # Get my guild
        success, response = self.run_test(
            "Get My Guild",
            "GET",
            "guild/my",
            200
        )
        
        if success and response.get("guild"):
            guild = response.get("guild")
            self.log(f"   Guild members: {len(guild.get('members', []))}")

    def test_events_system(self):
        """Test world events"""
        self.log("=== TESTING EVENTS SYSTEM ===", "SECTION")
        
        # Get current event
        success, response = self.run_test(
            "Get Current Event",
            "GET",
            "events/current",
            200
        )
        
        if success:
            event = response.get("event")
            if event:
                self.log(f"   Active event: {event.get('name')}")
                self.log(f"   Event HP: {event.get('hp')}/{event.get('max_hp')}")
                
                # Test attack event
                success, attack_response = self.run_test(
                    "Attack Event",
                    "POST",
                    "events/attack",
                    200,
                    data={"event_id": event["event_id"], "damage": 100}
                )
                
                if success:
                    self.log(f"   Attack damage: {attack_response.get('damage')}")
            else:
                self.log("   No active event currently")
                next_event = response.get("next_event")
                if next_event:
                    self.log(f"   Next event: {next_event.get('name')}")

    def test_leaderboards(self):
        """Test leaderboard endpoints"""
        self.log("=== TESTING LEADERBOARDS ===", "SECTION")
        
        # Test player leaderboard
        success, response = self.run_test(
            "Get Player Leaderboard",
            "GET",
            "leaderboard/players",
            200
        )
        
        if success:
            players = response.get("players", [])
            self.log(f"   Player leaderboard entries: {len(players)}")
        
        # Test guild leaderboard
        success, response = self.run_test(
            "Get Guild Leaderboard",
            "GET",
            "leaderboard/guilds",
            200
        )
        
        if success:
            guilds = response.get("guilds", [])
            self.log(f"   Guild leaderboard entries: {len(guilds)}")

    def cleanup(self):
        """Cleanup test data"""
        self.log("=== CLEANUP ===", "SECTION")
        
        # Leave guild if joined
        if self.guild_id:
            success, response = self.run_test(
                "Leave Guild",
                "POST",
                "guild/leave",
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
        self.log("🚀 Starting NEXUS BREACH API Test Suite", "START")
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