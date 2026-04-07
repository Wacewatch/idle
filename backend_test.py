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
        
        # Test registration
        test_user = {
            "email": "test@nexus.com",
            "password": "test123",
            "username": "TestHacker"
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
        
        # Test login
        login_data = {
            "email": test_user["email"],
            "password": test_user["password"]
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
        
        # Test classes
        success, classes_data = self.run_test(
            "Get Classes",
            "GET",
            "game/classes",
            200
        )
        
        if success and classes_data.get("classes"):
            self.log(f"   Found {len(classes_data['classes'])} classes")
        
        # Test zones
        success, zones_data = self.run_test(
            "Get Zones",
            "GET",
            "game/zones",
            200
        )
        
        if success and zones_data.get("zones"):
            self.log(f"   Found {len(zones_data['zones'])} zones")
        
        # Test rarities
        success, rarities_data = self.run_test(
            "Get Rarities",
            "GET",
            "game/rarities",
            200
        )
        
        if success and rarities_data.get("rarities"):
            self.log(f"   Found {len(rarities_data['rarities'])} rarities")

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
            # Create character
            success, response = self.run_test(
                "Create Character",
                "POST",
                "player/create",
                200,
                data={"player_class": "HACKER"}
            )
            
            if success:
                self.player_data = response.get("player")
                self.log(f"   Created {self.player_data.get('class')} character")
        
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

    def test_combat_system(self):
        """Test combat mechanics"""
        self.log("=== TESTING COMBAT SYSTEM ===", "SECTION")
        
        if not self.player_data:
            self.log("❌ No player data available for combat testing", "FAIL")
            return
        
        # Test combat
        success, response = self.run_test(
            "Combat Action",
            "POST",
            "player/combat",
            200
        )
        
        if success:
            self.log(f"   Damage dealt: {response.get('damage_dealt')}")
            self.log(f"   Enemy killed: {response.get('killed')}")
            if response.get('loot'):
                self.log(f"   Loot dropped: {response.get('loot', {}).get('name')}")
        
        # Test zone change
        success, response = self.run_test(
            "Change Zone",
            "POST",
            "player/change-zone",
            200,
            params={"zone_id": 1}
        )
        
        if success:
            self.log(f"   Changed to zone: {response.get('zone', {}).get('name')}")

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
                    data={"item_id": item["id"], "slot": item["slot"]}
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